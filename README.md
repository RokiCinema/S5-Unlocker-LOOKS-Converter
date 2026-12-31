# S5 Unlocker LOOKS Converter

Convert 3D `.cube` LUTs into native BIN files for the **LOOKS plugin** in [S5 Unlocker](https://github.com/rileydeacon/s5-unlocker).

## Usage

```bash
python3 roki_look_converter.py MyLook.cube --vlog --style 31 --name KODAK
```

The converter creates:

```text
S5PLUG/LOOKS/KODAK_31.BIN
```

**Filename restriction:** The filename prefix must not exceed 8 characters (excluding the `_31` to `_39` suffix).

## LOOK slots

The filename suffix selects the My Photo Style slot:

| BIN suffix | My Photo Style |
|---|---|
| `_31.BIN` | My Photo Style 2 |
| `_32.BIN` | My Photo Style 3 |
| `_33.BIN` | My Photo Style 4 |
| `_34.BIN` | My Photo Style 5 |
| `_35.BIN` | My Photo Style 6 |
| `_36.BIN` | My Photo Style 7 |
| `_37.BIN` | My Photo Style 8 |
| `_38.BIN` | My Photo Style 9 |
| `_39.BIN` | My Photo Style 10 |

My Photo Style 1 remains reserved for ARIA.

## Note when using LOOKS

When using LOOKS directly in the camera, **always use 10-bit 4:2:0 or 8-bit 4:2:0 recording**.
Recording in **10-bit 4:2:2** can cause visible image artifacts, particularly when using complex camera matching LUTs created with software such as CineMatch or FilmConvert.
**To avoid these artifacts, use 4:2:0 recording whenever LOOKS is enabled in the camera.**
