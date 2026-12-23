"""Применение проверенного IPS-патча к американской версии Aerobiz Supersonic."""

import argparse
import hashlib
import struct
import zlib
from pathlib import Path

PATCH = Path(__file__).resolve().parent / "release" / "Aerobiz Supersonic (USA to RU).ips"
USA_SHA256 = "d1d12c8696baf50b62d6a6e82f167915305ee39296c0124a148fcd4b28581561"
IPS_SHA256 = "6f1c7fb1aef37773ca1fd8d049cf401da9bcd82ce74421c15281b13fb3a85226"
RUS_SHA256 = "ac6f2f71dca6066de961519764fa2cc71fd3f7a7067030dbebf923dead818c5c"


def apply_translation(original: bytes) -> bytes:
    if hashlib.sha256(original).hexdigest() != USA_SHA256:
        raise ValueError("Нужен оригинальный образ USA размером 1 МиБ с CRC32 9377F1B5.")
    patch = PATCH.read_bytes()
    if hashlib.sha256(patch).hexdigest() != IPS_SHA256:
        raise ValueError("Контрольная сумма патча не совпала. Скачайте проект заново.")

    # В этом выпуске все записи IPS хранятся без RLE.
    result = bytearray(original)
    pos = 5
    while patch[pos:pos + 3] != b"EOF":
        offset = int.from_bytes(patch[pos:pos + 3], "big")
        length = int.from_bytes(patch[pos + 3:pos + 5], "big")
        pos += 5
        if not length or offset + length > len(result) or pos + length > len(patch):
            raise ValueError("Некорректная запись IPS.")
        result[offset:offset + length] = patch[pos:pos + length]
        pos += length

    checksum = sum(word for word, in struct.iter_unpack(">H", result[512:])) & 0xFFFF
    if checksum != int.from_bytes(result[398:400], "big"):
        raise ValueError("Ошибка контрольной суммы Mega Drive.")
    if hashlib.sha256(result).hexdigest() != RUS_SHA256:
        raise ValueError("Итоговый образ не прошёл проверку.")
    return bytes(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, help="Путь к исходному образу USA")
    parser.add_argument("output", nargs="?", type=Path, default=Path("Aerobiz Supersonic (RU).gen"))
    args = parser.parse_args()
    try:
        translated = apply_translation(args.original.read_bytes())
        with args.output.open("xb") as file:
            file.write(translated)
    except FileExistsError:
        parser.error("Выходной файл уже существует. Выберите другое имя.")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{args.output}  CRC32 {zlib.crc32(translated):08X}")


if __name__ == "__main__":
    main()
