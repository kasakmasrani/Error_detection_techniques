# Implementation and Analysis of Error Detection Techniques (Python UI)

A simple Tkinter-based UI to demonstrate and compare four error detection techniques:

- Vertical Redundancy Check (VRC – even parity)
- Longitudinal Redundancy Check (LRC)
- Checksum (8-bit, 1's complement)
- Cyclic Redundancy Check (CRC)

## Run

```bash
python main.py
```

## Notes

- Input is a binary string for VRC, LRC, and CRC.
- Checksum supports ASCII text or binary (toggle in UI).
- The UI shows the computed codeword/check values and verification results.
