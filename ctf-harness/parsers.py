"""Bounded static inspection. Does not execute artifacts or make requests."""
from __future__ import annotations

import collections
import hashlib
import io
import json
import math
import re
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 32 * 1024 * 1024
LIMIT = 100


def detect(data: bytes, suffix: str) -> str:
    if data.startswith(b"\x7fELF"):
        return "elf"
    if data.startswith(b"MZ"):
        return "pe"
    if data.startswith(b"PK\x03\x04") or data.startswith(b"PK\x05\x06"):
        return "apk" if suffix.lower() == ".apk" else "zip"
    if data.startswith(b"%PDF-"):
        return "pdf"
    if data.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        return "office"
    if data.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a")):
        return "image"
    if data[:4] in (b"\xd4\xc3\xb2\xa1", b"\xa1\xb2\xc3\xd4", b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d", b"\x0a\x0d\x0d\x0a"):
        return "pcap"
    if suffix.lower() == ".har":
        return "har"
    return "summary"


def inspect(path: Path, kind: str = "auto") -> dict:
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Parser limit is 32 MiB; preserve the original and inspect a documented subset.")
    data = path.read_bytes()
    detected = detect(data, path.suffix)
    kind = detected if kind == "auto" else kind
    result = {"kind": kind, "detected_format": detected, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    source = io.BytesIO(data)
    if kind == "summary":
        counts = collections.Counter(data)
        entropy = -sum((n / len(data)) * math.log2(n / len(data)) for n in counts.values()) if data else 0
        result.update(entropy_bits_per_byte=round(entropy, 4), prefix_hex=data[:32].hex(), suffix=path.suffix)
    elif kind == "strings":
        found = []
        for match in re.finditer(rb"[\x20-\x7e]{6,}", data):
            found.append({"file_offset": match.start(), "text": match.group()[:200].decode("ascii"), "text_truncated": len(match.group()) > 200})
            if len(found) > LIMIT:
                break
        result.update(strings=found[:LIMIT], truncated=len(found) > LIMIT)
    elif kind == "elf":
        from elftools.elf.elffile import ELFFile
        elf = ELFFile(source)
        sections = [{"name": s.name[:200], "type": str(s["sh_type"]), "size": s["sh_size"]} for s in list(elf.iter_sections())[:LIMIT]]
        result.update(bits=elf.elfclass, little_endian=elf.little_endian, machine=elf["e_machine"], file_type=elf["e_type"], entrypoint=elf["e_entry"], sections=sections, total_sections=elf.num_sections(), has_dwarf=elf.has_dwarf_info(strict=True))
    elif kind == "pe":
        import pefile
        pe = pefile.PE(data=data, fast_load=True)
        result.update(machine=pe.FILE_HEADER.Machine, timestamp=pe.FILE_HEADER.TimeDateStamp, subsystem=pe.OPTIONAL_HEADER.Subsystem, entrypoint_rva=pe.OPTIONAL_HEADER.AddressOfEntryPoint, image_base=pe.OPTIONAL_HEADER.ImageBase, sections=[{"name": s.Name.rstrip(b"\x00").decode("ascii", "replace"), "raw_size": s.SizeOfRawData, "virtual_size": s.Misc_VirtualSize} for s in pe.sections[:LIMIT]], total_sections=len(pe.sections))
        pe.close()
    elif kind == "disasm":
        from capstone import Cs, CS_ARCH_ARM, CS_ARCH_ARM64, CS_ARCH_X86, CS_MODE_32, CS_MODE_64, CS_MODE_ARM, CS_MODE_LITTLE_ENDIAN
        code, address, machine = b"", 0, None
        if detected == "elf":
            from elftools.elf.elffile import ELFFile
            elf = ELFFile(source)
            machine, address = elf["e_machine"], elf["e_entry"]
            section = next((s for s in elf.iter_sections() if s["sh_addr"] <= address < s["sh_addr"] + s["sh_size"]), None)
            if section is None:
                section = next((s for s in elf.iter_sections() if s["sh_flags"] & 4 and s["sh_size"]), None)
                address = section["sh_addr"] if section is not None else 0
            if section is not None:
                offset = max(0, address - section["sh_addr"])
                code = section.data()[offset:offset + 4096]
            mapping = {"EM_X86_64": (CS_ARCH_X86, CS_MODE_64), "EM_386": (CS_ARCH_X86, CS_MODE_32),
                       "EM_ARM": (CS_ARCH_ARM, CS_MODE_ARM | CS_MODE_LITTLE_ENDIAN),
                       "EM_AARCH64": (CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)}
        elif detected == "pe":
            import pefile
            pe = pefile.PE(data=data, fast_load=True)
            machine = pe.FILE_HEADER.Machine
            rva = pe.OPTIONAL_HEADER.AddressOfEntryPoint
            address = pe.OPTIONAL_HEADER.ImageBase + rva
            offset = pe.get_offset_from_rva(rva)
            code = data[offset:offset + 4096]
            mapping = {0x8664: (CS_ARCH_X86, CS_MODE_64), 0x14C: (CS_ARCH_X86, CS_MODE_32),
                       0x1C0: (CS_ARCH_ARM, CS_MODE_ARM | CS_MODE_LITTLE_ENDIAN),
                       0xAA64: (CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)}
            pe.close()
        else:
            raise ValueError("Disassembly requires a detected ELF or PE file")
        if machine not in mapping or not code:
            raise ValueError("Unsupported machine or entry section for bounded disassembly")
        engine = Cs(*mapping[machine])
        rows = []
        for instruction in engine.disasm(code, address, count=LIMIT):
            rows.append({"address": instruction.address, "bytes": bytes(instruction.bytes).hex(),
                         "mnemonic": instruction.mnemonic, "operands": instruction.op_str})
        result.update(machine=machine, start_address=address, instructions=rows,
                      bytes_examined=len(code), bounded=True, executed=False)
    elif kind == "zip":
        with zipfile.ZipFile(source) as archive:
            members = archive.infolist()
            rows = []
            for member in members[:LIMIT]:
                normalized = member.filename.replace("\\", "/")
                unsafe = normalized.startswith("/") or ".." in normalized.split("/") or ":" in normalized
                rows.append({"name": member.filename[:300], "size": member.file_size, "compressed_size": member.compress_size, "encrypted": bool(member.flag_bits & 1), "unsafe_extraction_path": unsafe})
            result.update(members=rows, total_members=len(members), total_uncompressed_bytes=sum(x.file_size for x in members), truncated=len(members) > LIMIT, extracted=False)
    elif kind == "apk":
        from androguard.core.apk import APK
        apk = APK(str(path))
        result.update(package=apk.get_package(), app_name=apk.get_app_name(), main_activity=apk.get_main_activity(),
                      min_sdk=apk.get_min_sdk_version(), target_sdk=apk.get_target_sdk_version(),
                      permissions=sorted(apk.get_permissions())[:LIMIT], activities=sorted(apk.get_activities())[:LIMIT],
                      services=sorted(apk.get_services())[:LIMIT], receivers=sorted(apk.get_receivers())[:LIMIT],
                      native_libraries=sorted(apk.get_libraries())[:LIMIT], files_examined=len(apk.get_files()),
                      code_executed=False)
    elif kind == "image":
        from PIL import Image
        with Image.open(source) as img:
            result.update(format=img.format, width=img.width, height=img.height, mode=img.mode, frames=getattr(img, "n_frames", 1), metadata_keys=sorted(str(x) for x in img.info)[:LIMIT])
            img.verify()
    elif kind == "pdf":
        from pypdf import PdfReader
        reader = PdfReader(source)
        result["encrypted"] = reader.is_encrypted
        if not reader.is_encrypted:
            result.update(pages=len(reader.pages), metadata_keys=sorted(str(x) for x in (reader.metadata or {}))[:LIMIT])
    elif kind == "office":
        from oletools.olevba import VBA_Parser
        parser = VBA_Parser(str(path))
        try:
            has_macros = bool(parser.detect_vba_macros())
            findings = []
            if has_macros:
                for finding_type, keyword, description in parser.analyze_macros(show_decoded_strings=False):
                    findings.append({"type": str(finding_type)[:80], "keyword": str(keyword)[:160],
                                     "description": str(description)[:300]})
                    if len(findings) == LIMIT:
                        break
            result.update(has_vba_macros=has_macros, findings=findings,
                          macro_source_returned=False, macro_executed=False)
        finally:
            parser.close()
    elif kind == "har":
        archive = json.loads(data)
        entries = archive["log"]["entries"]
        if not isinstance(entries, list):
            raise ValueError("HAR entries must be a list")
        rows = []
        for entry in entries[:LIMIT]:
            request, response = entry.get("request", {}), entry.get("response", {})
            url = urlsplit(request.get("url", ""))
            rows.append({"method": request.get("method"), "host": url.hostname, "path": url.path[:300], "status": response.get("status"), "mime_type": response.get("content", {}).get("mimeType"), "time_ms": entry.get("time")})
        result.update(entries=rows, total_entries=len(entries), truncated=len(entries) > LIMIT, omitted="Query strings, userinfo, headers, cookies, request and response bodies. Paths may still contain sensitive values.")
    elif kind == "pcap":
        import dpkt
        reader = dpkt.pcapng.Reader(source) if data[:4] == b"\x0a\x0d\x0d\x0a" else dpkt.pcap.Reader(source)
        count, captured_bytes, first, last, truncated = 0, 0, None, None, False
        protocols, endpoints, ports = collections.Counter(), collections.Counter(), collections.Counter()
        for timestamp, packet in reader:
            if count == 10000:
                truncated = True
                break
            count += 1
            captured_bytes += len(packet)
            first = float(timestamp) if first is None else first
            last = float(timestamp)
            try:
                frame = dpkt.ethernet.Ethernet(packet)
                network = frame.data
                if isinstance(network, (dpkt.ip.IP, dpkt.ip6.IP6)):
                    label = "ipv4" if isinstance(network, dpkt.ip.IP) else "ipv6"
                    protocols[label] += 1
                    endpoints[str(network.src)] += 1
                    endpoints[str(network.dst)] += 1
                    transport = network.data
                    if isinstance(transport, dpkt.tcp.TCP):
                        protocols["tcp"] += 1
                        ports[f"tcp/{transport.sport}"] += 1
                        ports[f"tcp/{transport.dport}"] += 1
                    elif isinstance(transport, dpkt.udp.UDP):
                        protocols["udp"] += 1
                        ports[f"udp/{transport.sport}"] += 1
                        ports[f"udp/{transport.dport}"] += 1
            except (ValueError, dpkt.UnpackError):
                protocols["unparsed"] += 1
        result.update(packets_examined=count, captured_bytes=captured_bytes, first_timestamp=first, last_timestamp=last,
                      truncated=truncated, linktype=reader.datalink(), protocols=dict(protocols.most_common(30)),
                      endpoint_byte_strings=dict(endpoints.most_common(30)), ports=dict(ports.most_common(30)),
                      payloads_included=False, streams_reassembled=False)
    else:
        raise ValueError(f"Unsupported parser: {kind}")
    return result
