# Before/after examples for jemalloc cards (1 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## jemalloc-NNN /{p=1;print;next} /^## /{p=0} p' jemalloc.md

## jemalloc-015 — Skip checks and preparation the source already guarantees or the next step will overwrite

### liquid-dsp f394199bd 2026-10-04 · `src/matrix/src/matrix.math.proto.c` · `matrix_mul_transpose`
Signal: a loop that zeroes an output buffer immediately before a loop nest that writes every output element by plain assignment.
Source: https://github.com/jgaeddert/liquid-dsp/commit/f394199bd (MIT)
Before:
```c
    // clear _xxT
    for (i=0; i<_m*_m; i++)
        _xxT[i] = 0.0f;

    T sum = 0;
    for (r=0; r<_m; r++) {
        for (c=0; c<_m; c++) {
            sum = 0.0f;
            for (i=0; i<_n; i++)
                sum += /* x(r,i) * x(c,i) */;
            _xxT[r*_m + c] = sum;
        }
    }
```
After:
```c
    T sum;
    for (r=0; r<_m; r++) {
        for (c=0; c<_m; c++) {
            sum = 0.0f;
            for (i=0; i<_n; i++)
                sum += /* x(r,i) * x(c,i) */;
            _xxT[r*_m + c] = sum;
        }
    }
```

### liquid-dsp 1c7f09661 2011-02-17 · `src/fec/src/fec_hamming74.c` · `fec_hamming74_decode`
Signal: a memset or zero-fill of an output array immediately before a loop that assigns or packs every element of that array.
Source: https://github.com/jgaeddert/liquid-dsp/commit/1c7f09661 (MIT)
Before:
```c
unsigned int enc_msg_len = fec_block_get_enc_msg_len(_dec_msg_len,4,7);

// clear output array
memset(_msg_dec, 0x00, _dec_msg_len*sizeof(unsigned char));

for (i=0; i<_dec_msg_len; i++) {
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r0);  k += 7;
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r1);  k += 7;
    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];
    _msg_dec[i] = (s0 << 4) | s1;
}
```
After:
```c
unsigned int enc_msg_len = fec_block_get_enc_msg_len(_dec_msg_len,4,7);

for (i=0; i<_dec_msg_len; i++) {
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r0);  k += 7;
    liquid_unpack_array(_msg_enc, enc_msg_len, k, 7, &r1);  k += 7;
    s0 = hamming74_dec_gentab[r0];
    s1 = hamming74_dec_gentab[r1];
    _msg_dec[i] = (s0 << 4) | s1;
}
```
