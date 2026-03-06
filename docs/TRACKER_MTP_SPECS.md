# Tracker MTP Specification: Hex & File Structure

## File Size Architecture
* **Payload:** 12 tracks × 128 steps × 6 bytes per step.
* **Total File Size:** 9,260 bytes (9,256 byte payload + 4 byte CRC).

## Step Architecture (6 Bytes)
Each step is programmed sequentially using a strict 6-byte structure:
* **Byte 0:** Note 
* **Byte 1:** Instrument
* **Byte 2:** FX1 Type
* **Byte 3:** FX1 Value
* **Byte 4:** FX2 Type
* **Byte 5:** FX2 Value

## Chord FX Specification
The Tracker writes Chord FX data primarily to the FX2 slot. The base note is extracted from Byte 0, while the interval matrix is resolved via the FX Value byte mapping.

* **Chord FX Type ID:** `0x0E`

### Verified Hex-to-Interval Mappings
The FX Value byte acts as an integer key that maps to a specific semitone interval array:
* **Minor (037):** Hex `0x04` -> `[0, 3, 7]`
* **Major (047):** Hex `0x05` -> `[0, 4, 7]`
* **Minor 7 (037A):** Hex `0x14` -> `[0, 3, 7, 10]`