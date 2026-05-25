import random
import tkinter as tk
from tkinter import ttk, messagebox

from algorithms import (
    _flip_bits_at,
    _validate_binary,
    checksum_ones_complement,
    checksum_verify,
    crc_codeword,
    crc_remainder,
    crc_verify,
    lrc_even_parity,
    lrc_verify_even,
    vrc_even_parity,
    vrc_verify_even,
)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Error Detection Techniques - Python UI")
        self.geometry("900x640")
        self.minsize(840, 600)

        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        notebook.add(self._build_vrc_tab(notebook), text="VRC")
        notebook.add(self._build_lrc_tab(notebook), text="LRC")
        notebook.add(self._build_checksum_tab(notebook), text="Checksum")
        notebook.add(self._build_crc_tab(notebook), text="CRC")
        notebook.add(self._build_analysis_tab(notebook), text="Analysis")

    # -------- VRC --------
    def _build_vrc_tab(self, parent):
        frame = ttk.Frame(parent, padding=12)

        ttk.Label(frame, text="Input binary data bits").grid(row=0, column=0, sticky="w")
        self.vrc_input = ttk.Entry(frame, width=60)
        self.vrc_input.grid(row=1, column=0, sticky="we", pady=4)

        btns = ttk.Frame(frame)
        btns.grid(row=2, column=0, sticky="w", pady=6)
        ttk.Button(btns, text="Generate Codeword", command=self._vrc_generate).grid(row=0, column=0, padx=4)
        ttk.Button(btns, text="Verify Codeword", command=self._vrc_verify).grid(row=0, column=1, padx=4)

        self.vrc_output = tk.Text(frame, height=8, wrap="word")
        self.vrc_output.grid(row=3, column=0, sticky="nsew", pady=6)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(3, weight=1)
        return frame

    def _vrc_generate(self):
        self.vrc_output.delete("1.0", "end")
        data = self.vrc_input.get().strip()
        try:
            codeword = vrc_even_parity(data)
            self.vrc_output.insert("end", f"Codeword (even parity): {codeword}\n")
            self.vrc_output.insert("end", f"Parity bit: {codeword[-1]}")
        except ValueError as e:
            messagebox.showerror("VRC Error", str(e))

    def _vrc_verify(self):
        self.vrc_output.delete("1.0", "end")
        codeword = self.vrc_input.get().strip()
        try:
            ok = vrc_verify_even(codeword)
            self.vrc_output.insert("end", f"Verification: {'PASS' if ok else 'FAIL'}")
        except ValueError as e:
            messagebox.showerror("VRC Error", str(e))

    # -------- LRC --------
    def _build_lrc_tab(self, parent):
        frame = ttk.Frame(parent, padding=12)

        ttk.Label(frame, text="Enter binary blocks (one per line)").grid(row=0, column=0, sticky="w")
        self.lrc_input = tk.Text(frame, height=8, wrap="none")
        self.lrc_input.grid(row=1, column=0, sticky="nsew", pady=4)

        btns = ttk.Frame(frame)
        btns.grid(row=2, column=0, sticky="w", pady=6)
        ttk.Button(btns, text="Generate LRC", command=self._lrc_generate).grid(row=0, column=0, padx=4)
        ttk.Button(btns, text="Verify LRC", command=self._lrc_verify).grid(row=0, column=1, padx=4)

        self.lrc_output = tk.Text(frame, height=10, wrap="word")
        self.lrc_output.grid(row=3, column=0, sticky="nsew", pady=6)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)
        frame.rowconfigure(3, weight=1)
        return frame

    def _lrc_generate(self):
        self.lrc_output.delete("1.0", "end")
        raw = self.lrc_input.get("1.0", "end").strip()
        blocks = [line.strip() for line in raw.splitlines() if line.strip()]
        try:
            lrc, matrix = lrc_even_parity(blocks)
            self.lrc_output.insert("end", f"LRC (even parity): {lrc}\n\n")
            self.lrc_output.insert("end", "Blocks + LRC:\n" + matrix)
        except ValueError as e:
            messagebox.showerror("LRC Error", str(e))

    def _lrc_verify(self):
        self.lrc_output.delete("1.0", "end")
        raw = self.lrc_input.get("1.0", "end").strip()
        blocks = [line.strip() for line in raw.splitlines() if line.strip()]
        try:
            ok = lrc_verify_even(blocks)
            self.lrc_output.insert("end", f"Verification: {'PASS' if ok else 'FAIL'}")
        except ValueError as e:
            messagebox.showerror("LRC Error", str(e))

    # -------- Checksum --------
    def _build_checksum_tab(self, parent):
        frame = ttk.Frame(parent, padding=12)

        ttk.Label(frame, text="Input (ASCII text or binary)").grid(row=0, column=0, sticky="w")
        self.checksum_input = tk.Text(frame, height=6, wrap="word")
        self.checksum_input.grid(row=1, column=0, sticky="nsew", pady=4)

        opts = ttk.Frame(frame)
        opts.grid(row=2, column=0, sticky="w")
        self.checksum_mode = tk.StringVar(value="text")
        ttk.Radiobutton(opts, text="Text", variable=self.checksum_mode, value="text").grid(row=0, column=0, padx=4)
        ttk.Radiobutton(opts, text="Binary", variable=self.checksum_mode, value="binary").grid(row=0, column=1, padx=4)

        self.checksum_word = tk.StringVar(value="8")
        ttk.Label(opts, text="Word size").grid(row=0, column=2, padx=(16, 4))
        ttk.Combobox(opts, textvariable=self.checksum_word, values=["8", "16"], width=4, state="readonly").grid(row=0, column=3)

        btns = ttk.Frame(frame)
        btns.grid(row=3, column=0, sticky="w", pady=6)
        ttk.Button(btns, text="Compute Checksum", command=self._checksum_generate).grid(row=0, column=0, padx=4)
        ttk.Button(btns, text="Verify Checksum", command=self._checksum_verify).grid(row=0, column=1, padx=4)

        self.checksum_value = ttk.Entry(frame)
        self.checksum_value.grid(row=4, column=0, sticky="we", pady=4)
        self._checksum_placeholder = "Checksum (hex) for verify"
        self.checksum_value.insert(0, self._checksum_placeholder)
        self.checksum_value.bind("<FocusIn>", self._clear_checksum_placeholder)
        self.checksum_value.bind("<FocusOut>", self._restore_checksum_placeholder)

        self.checksum_output = tk.Text(frame, height=8, wrap="word")
        self.checksum_output.grid(row=5, column=0, sticky="nsew", pady=6)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)
        frame.rowconfigure(5, weight=1)
        return frame

    def _checksum_generate(self):
        self.checksum_output.delete("1.0", "end")
        raw = self.checksum_input.get("1.0", "end").strip()
        mode = self.checksum_mode.get()
        word_size = int(self.checksum_word.get())

        try:
            if mode == "binary":
                if not _validate_binary(raw) or len(raw) % 8 != 0:
                    raise ValueError("Binary input must be non-empty and in 8-bit multiples.")
                data = bytes(int(raw[i:i + 8], 2) for i in range(0, len(raw), 8))
            else:
                data = raw.encode("utf-8")

            cs = checksum_ones_complement(data, word_size=word_size)
            self.checksum_output.insert("end", f"Checksum (1's complement, {word_size}-bit): 0x{cs:0{word_size // 4}X}\n")
            self.checksum_output.insert("end", f"Decimal: {cs}\n")
        except ValueError as e:
            messagebox.showerror("Checksum Error", str(e))

    def _checksum_verify(self):
        self.checksum_output.delete("1.0", "end")
        raw = self.checksum_input.get("1.0", "end").strip()
        mode = self.checksum_mode.get()
        word_size = int(self.checksum_word.get())
        cs_hex = self.checksum_value.get().strip().lower().replace("0x", "")

        try:
            if mode == "binary":
                if not _validate_binary(raw) or len(raw) % 8 != 0:
                    raise ValueError("Binary input must be non-empty and in 8-bit multiples.")
                data = bytes(int(raw[i:i + 8], 2) for i in range(0, len(raw), 8))
            else:
                data = raw.encode("utf-8")

            if not cs_hex or cs_hex == self._checksum_placeholder.lower().replace("0x", ""):
                raise ValueError("Enter checksum hex value to verify.")
            checksum_val = int(cs_hex, 16)

            ok = checksum_verify(data, checksum_val, word_size=word_size)
            self.checksum_output.insert("end", f"Verification: {'PASS' if ok else 'FAIL'}")
        except ValueError as e:
            messagebox.showerror("Checksum Error", str(e))

    def _clear_checksum_placeholder(self, _event):
        if self.checksum_value.get().strip() == self._checksum_placeholder:
            self.checksum_value.delete(0, "end")

    def _restore_checksum_placeholder(self, _event):
        if not self.checksum_value.get().strip():
            self.checksum_value.insert(0, self._checksum_placeholder)

    # -------- CRC --------
    def _build_crc_tab(self, parent):
        frame = ttk.Frame(parent, padding=12)

        ttk.Label(frame, text="Input binary data bits").grid(row=0, column=0, sticky="w")
        self.crc_input = ttk.Entry(frame, width=60)
        self.crc_input.grid(row=1, column=0, sticky="we", pady=4)

        gen_frame = ttk.Frame(frame)
        gen_frame.grid(row=2, column=0, sticky="w")
        ttk.Label(gen_frame, text="Generator polynomial (binary)").grid(row=0, column=0, padx=(0, 6))
        self.crc_gen = ttk.Entry(gen_frame, width=24)
        self.crc_gen.grid(row=0, column=1)
        self.crc_gen.insert(0, "1101")

        btns = ttk.Frame(frame)
        btns.grid(row=3, column=0, sticky="w", pady=6)
        ttk.Button(btns, text="Generate CRC Codeword", command=self._crc_generate).grid(row=0, column=0, padx=4)
        ttk.Button(btns, text="Verify CRC Codeword", command=self._crc_verify).grid(row=0, column=1, padx=4)

        self.crc_output = tk.Text(frame, height=10, wrap="word")
        self.crc_output.grid(row=4, column=0, sticky="nsew", pady=6)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(4, weight=1)
        return frame

    def _crc_generate(self):
        self.crc_output.delete("1.0", "end")
        data = self.crc_input.get().strip()
        gen = self.crc_gen.get().strip()
        try:
            r = crc_remainder(data, gen)
            codeword = data + r
            self.crc_output.insert("end", f"Remainder: {r}\n")
            self.crc_output.insert("end", f"Codeword: {codeword}\n")
        except ValueError as e:
            messagebox.showerror("CRC Error", str(e))

    def _crc_verify(self):
        self.crc_output.delete("1.0", "end")
        codeword = self.crc_input.get().strip()
        gen = self.crc_gen.get().strip()
        try:
            ok = crc_verify(codeword, gen)
            self.crc_output.insert("end", f"Verification: {'PASS' if ok else 'FAIL'}")
        except ValueError as e:
            messagebox.showerror("CRC Error", str(e))

    # -------- Analysis (Error Injection) --------
    def _build_analysis_tab(self, parent):
        frame = ttk.Frame(parent, padding=12)

        ttk.Label(frame, text="Input binary data bits (used for VRC/LRC/CRC/Checksum)").grid(
            row=0, column=0, sticky="w"
        )
        self.analysis_input = ttk.Entry(frame, width=70)
        self.analysis_input.grid(row=1, column=0, sticky="we", pady=4)

        opts = ttk.Frame(frame)
        opts.grid(row=2, column=0, sticky="w", pady=6)

        ttk.Label(opts, text="LRC block size").grid(row=0, column=0, padx=(0, 6))
        self.analysis_block = ttk.Entry(opts, width=6)
        self.analysis_block.grid(row=0, column=1, padx=(0, 16))
        self.analysis_block.insert(0, "8")

        ttk.Label(opts, text="CRC generator (binary)").grid(row=0, column=2, padx=(0, 6))
        self.analysis_gen = ttk.Entry(opts, width=16)
        self.analysis_gen.grid(row=0, column=3, padx=(0, 16))
        self.analysis_gen.insert(0, "1101")

        ttk.Label(opts, text="Bit indices (optional, comma-separated)").grid(row=0, column=4, padx=(0, 6))
        self.analysis_index = ttk.Entry(opts, width=16)
        self.analysis_index.grid(row=0, column=5)

        ttk.Label(opts, text="Random flip count").grid(row=0, column=6, padx=(16, 6))
        self.analysis_flip_count = ttk.Entry(opts, width=6)
        self.analysis_flip_count.grid(row=0, column=7)
        self.analysis_flip_count.insert(0, "2")

        btns = ttk.Frame(frame)
        btns.grid(row=3, column=0, sticky="w", pady=6)
        ttk.Button(btns, text="Run Analysis", command=self._analysis_run).grid(row=0, column=0, padx=4)
        ttk.Button(btns, text="Run with Random Error", command=self._analysis_run_random).grid(
            row=0, column=1, padx=4
        )

        self.analysis_output = tk.Text(frame, height=16, wrap="word")
        self.analysis_output.grid(row=4, column=0, sticky="nsew", pady=6)

        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(4, weight=1)
        return frame

    def _analysis_run(self):
        self._analysis_execute(use_random=False)

    def _analysis_run_random(self):
        self._analysis_execute(use_random=True)

    def _analysis_execute(self, use_random: bool):
        self.analysis_output.delete("1.0", "end")
        data_bits = self.analysis_input.get().strip()
        block_size_raw = self.analysis_block.get().strip()
        gen = self.analysis_gen.get().strip()
        index_raw = self.analysis_index.get().strip()
        flip_count_raw = self.analysis_flip_count.get().strip()

        try:
            if not _validate_binary(data_bits):
                raise ValueError("Input must be a non-empty binary string.")

            if not block_size_raw.isdigit() or int(block_size_raw) <= 0:
                raise ValueError("LRC block size must be a positive integer.")
            block_size = int(block_size_raw)

            if not _validate_binary(gen) or gen[0] != "1":
                raise ValueError("CRC generator must be a binary string starting with 1.")

            bit_indices = []
            if index_raw:
                parts = [p.strip() for p in index_raw.split(",") if p.strip()]
                if not parts:
                    raise ValueError("Bit indices must be comma-separated integers.")
                for p in parts:
                    if not p.isdigit():
                        raise ValueError("Bit indices must be non-negative integers.")
                    bit_indices.append(int(p))

            if flip_count_raw:
                if not flip_count_raw.isdigit() or int(flip_count_raw) <= 0:
                    raise ValueError("Random flip count must be a positive integer.")
                flip_count = int(flip_count_raw)
            else:
                flip_count = 1

            if use_random:
                if flip_count > len(data_bits):
                    raise ValueError("Random flip count cannot exceed data length.")
                flip_indices = random.sample(range(len(data_bits)), flip_count)
            else:
                if bit_indices:
                    if any(idx >= len(data_bits) for idx in bit_indices):
                        raise ValueError("Bit indices must be within data length.")
                    flip_indices = bit_indices
                else:
                    if flip_count > len(data_bits):
                        raise ValueError("Random flip count cannot exceed data length.")
                    flip_indices = random.sample(range(len(data_bits)), flip_count)

            flip_indices = sorted(set(flip_indices))

            # -------- VRC --------
            vrc_codeword = vrc_even_parity(data_bits)
            vrc_corrupt = _flip_bits_at(vrc_codeword, flip_indices)
            vrc_ok = vrc_verify_even(vrc_corrupt)
            vrc_detected = not vrc_ok

            # -------- LRC --------
            if len(data_bits) % block_size != 0:
                raise ValueError("For LRC analysis, data length must be a multiple of block size.")
            blocks = [data_bits[i:i + block_size] for i in range(0, len(data_bits), block_size)]
            lrc_bits, _ = lrc_even_parity(blocks)
            lrc_flat = "".join(blocks) + lrc_bits
            lrc_corrupt_flat = _flip_bits_at(lrc_flat, flip_indices)
            lrc_blocks = [
                lrc_corrupt_flat[i:i + block_size]
                for i in range(0, len(lrc_corrupt_flat) - block_size, block_size)
            ]
            lrc_tail = lrc_corrupt_flat[-block_size:]
            lrc_ok = lrc_verify_even(lrc_blocks + [lrc_tail])
            lrc_detected = not lrc_ok

            # -------- Checksum (8-bit, 1's complement) --------
            if len(data_bits) % 8 != 0:
                raise ValueError("For checksum analysis, data length must be a multiple of 8 bits.")
            data_bytes = bytes(int(data_bits[i:i + 8], 2) for i in range(0, len(data_bits), 8))
            checksum_val = checksum_ones_complement(data_bytes, word_size=8)
            checksum_corrupt_bits = _flip_bits_at(data_bits, flip_indices)
            corrupt_bytes = bytes(
                int(checksum_corrupt_bits[i:i + 8], 2)
                for i in range(0, len(checksum_corrupt_bits), 8)
            )
            checksum_ok = checksum_verify(corrupt_bytes, checksum_val, word_size=8)
            checksum_detected = not checksum_ok

            # -------- CRC --------
            crc_word = crc_codeword(data_bits, gen)
            crc_corrupt = _flip_bits_at(crc_word, flip_indices)
            crc_ok = crc_verify(crc_corrupt, gen)
            crc_detected = not crc_ok

            # -------- Output --------
            self.analysis_output.insert("end", "Error Injection Summary\n")
            self.analysis_output.insert("end", "=" * 26 + "\n\n")

            self.analysis_output.insert(
                "end",
                f"VRC:\n  Codeword: {vrc_codeword}\n  Corrupted (data bit(s) {flip_indices}): {vrc_corrupt}\n"
                f"  Detected: {'YES' if vrc_detected else 'NO'}\n\n",
            )

            self.analysis_output.insert(
                "end",
                f"LRC (block size {block_size}):\n  LRC: {lrc_bits}\n"
                f"  Corrupted (data bit(s) {flip_indices} in flattened data+LRC):\n  {lrc_corrupt_flat}\n"
                f"  Detected: {'YES' if lrc_detected else 'NO'}\n\n",
            )

            self.analysis_output.insert(
                "end",
                f"Checksum (8-bit, 1's complement):\n  Checksum: 0x{checksum_val:02X}\n"
                f"  Corrupted data (bit(s) {flip_indices}): {checksum_corrupt_bits}\n"
                f"  Detected: {'YES' if checksum_detected else 'NO'}\n\n",
            )

            self.analysis_output.insert(
                "end",
                f"CRC (generator {gen}):\n  Codeword: {crc_word}\n"
                f"  Corrupted (data bit(s) {flip_indices}): {crc_corrupt}\n"
                f"  Detected: {'YES' if crc_detected else 'NO'}\n",
            )

        except (ValueError, IndexError) as e:
            messagebox.showerror("Analysis Error", str(e))
