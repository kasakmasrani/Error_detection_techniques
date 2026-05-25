import random


def _validate_binary(s: str) -> bool:
    return all(ch in "01" for ch in s) and len(s) > 0


def vrc_even_parity(data_bits: str) -> str:
    if not _validate_binary(data_bits):
        raise ValueError("VRC expects a non-empty binary string.")
    ones = data_bits.count("1")
    parity = "0" if ones % 2 == 0 else "1"
    return data_bits + parity


def vrc_verify_even(codeword: str) -> bool:
    if not _validate_binary(codeword):
        raise ValueError("VRC expects a non-empty binary string.")
    return codeword.count("1") % 2 == 0


def lrc_even_parity(blocks: list[str]) -> tuple[str, str]:
    if not blocks:
        raise ValueError("LRC expects at least one block.")
    block_len = len(blocks[0])
    if block_len == 0:
        raise ValueError("LRC blocks must be non-empty.")
    for b in blocks:
        if not _validate_binary(b) or len(b) != block_len:
            raise ValueError("All LRC blocks must be equal-length binary strings.")

    lrc_bits = []
    for i in range(block_len):
        column_ones = sum(1 for b in blocks if b[i] == "1")
        lrc_bits.append("0" if column_ones % 2 == 0 else "1")
    lrc = "".join(lrc_bits)
    return lrc, "\n".join(blocks + [lrc])


def lrc_verify_even(blocks_with_lrc: list[str]) -> bool:
    if len(blocks_with_lrc) < 2:
        raise ValueError("LRC verify expects data blocks plus LRC.")
    lrc, _ = lrc_even_parity(blocks_with_lrc[:-1])
    return lrc == blocks_with_lrc[-1]


def checksum_ones_complement(data: bytes, word_size: int = 8) -> int:
    if word_size not in (8, 16):
        raise ValueError("word_size must be 8 or 16.")
    mask = (1 << word_size) - 1
    total = 0
    for byte in data:
        total += byte
        total = (total & mask) + (total >> word_size)
    checksum = (~total) & mask
    return checksum


def checksum_verify(data: bytes, checksum: int, word_size: int = 8) -> bool:
    if word_size not in (8, 16):
        raise ValueError("word_size must be 8 or 16.")
    mask = (1 << word_size) - 1
    total = 0
    for byte in data:
        total += byte
        total = (total & mask) + (total >> word_size)
    total += checksum
    total = (total & mask) + (total >> word_size)
    return (total & mask) == mask


def crc_remainder(data_bits: str, generator: str) -> str:
    if not _validate_binary(data_bits) or not _validate_binary(generator):
        raise ValueError("CRC expects non-empty binary strings.")
    if generator[0] != "1":
        raise ValueError("Generator must start with 1.")

    padded = data_bits + "0" * (len(generator) - 1)
    remainder = list(padded)
    gen = list(generator)

    for i in range(len(data_bits)):
        if remainder[i] == "1":
            for j in range(len(gen)):
                remainder[i + j] = "0" if remainder[i + j] == gen[j] else "1"

    return "".join(remainder[-(len(generator) - 1):])


def crc_codeword(data_bits: str, generator: str) -> str:
    r = crc_remainder(data_bits, generator)
    return data_bits + r


def crc_verify(codeword: str, generator: str) -> bool:
    if not _validate_binary(codeword) or not _validate_binary(generator):
        raise ValueError("CRC expects non-empty binary strings.")
    if generator[0] != "1":
        raise ValueError("Generator must start with 1.")

    remainder = list(codeword)
    gen = list(generator)

    for i in range(len(codeword) - len(generator) + 1):
        if remainder[i] == "1":
            for j in range(len(gen)):
                remainder[i + j] = "0" if remainder[i + j] == gen[j] else "1"

    return all(bit == "0" for bit in remainder[-(len(generator) - 1):])


def _flip_bit_at(bits: str, index: int) -> str:
    if index < 0 or index >= len(bits):
        raise IndexError("Bit index out of range.")
    flipped = "1" if bits[index] == "0" else "0"
    return bits[:index] + flipped + bits[index + 1:]


def _flip_random_bit(bits: str) -> tuple[str, int]:
    if not bits:
        raise ValueError("No bits to flip.")
    idx = random.randrange(0, len(bits))
    return _flip_bit_at(bits, idx), idx


def _flip_bits_at(bits: str, indices: list[int]) -> str:
    if not bits:
        raise ValueError("No bits to flip.")
    if not indices:
        raise ValueError("No bit indices provided.")
    result = bits
    for idx in sorted(set(indices)):
        result = _flip_bit_at(result, idx)
    return result
