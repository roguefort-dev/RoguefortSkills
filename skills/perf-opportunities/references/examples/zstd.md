# Before/after examples for zstd cards (2 cards)

Each `## <card id>` section holds one or more real changes, cut down to the lines that show the technique. They are distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## zstd-NNN /{p=1;print;next} /^## /{p=0} p' zstd.md

## zstd-032 — Skip derived work that low-effort modes don't benefit from

### Opus c4a95d16 2012-07-27 · `celt/celt.c` · `celt_encode_with_ec`
Signal: an extra full-size transform or analysis pass computed for every qualifying frame regardless of a speed/quality knob that the codec already exposes.
Source: https://github.com/xiph/opus/commit/c4a95d16 (BSD-3-Clause)
Before:
```c
ALLOC(bandLogE2, C*st->mode->nbEBands, opus_val16);
if (shortBlocks)
{
   VARDECL(celt_sig, freq2);
   ALLOC(freq2, CC*N, celt_sig);
   compute_mdcts(st->mode, 0, in, freq2, CC, LM);
   /* ... band energies into bandLogE2 ... */
}
```
After:
```c
ALLOC(bandLogE2, C*st->mode->nbEBands, opus_val16);
if (shortBlocks && st->complexity>=8)
{
   VARDECL(celt_sig, freq2);
   ALLOC(freq2, CC*N, celt_sig);
   compute_mdcts(st->mode, 0, in, freq2, CC, LM);
   /* ... band energies into bandLogE2 ... */
}
```

### Opus 8d43b185 2023-10-18 · `silk/PLC.c` · `silk_PLC_conceal`
Signal: An expensive optional processing stage that always runs regardless of a caller-configurable quality/complexity level.
Source: https://github.com/xiph/opus/commit/8d43b185 (BSD-3-Clause)
Before:
```c
if ( lpcnet != NULL && psDec->sPLC.fs_kHz == 16 ) {
    for( k = 0; k < psDec->nb_subfr; k += 2 ) {
        lpcnet_plc_conceal( lpcnet, frame + k * psDec->subfr_length );
    }
    for( i = 0; i < psDec->frame_length; i++ ) {
        sLPC_Q14_ptr[ MAX_LPC_ORDER + i ] = (int)floor(.5 + frame[ i ] * (float)(1 << 24) / prevGain_Q10[ 1 ] );
    }
}
```
After:
```c
if ( lpcnet != NULL && psDec->sPLC.fs_kHz == 16 ) {
    int run_deep_plc = psDec->sPLC.enable_deep_plc || lpcnet->fec_fill_pos != 0;
    if( run_deep_plc ) {
        for( k = 0; k < psDec->nb_subfr; k += 2 ) {
            lpcnet_plc_conceal( lpcnet, frame + k * psDec->subfr_length );
        }
        for( i = 0; i < psDec->frame_length; i++ ) {
            sLPC_Q14_ptr[ MAX_LPC_ORDER + i ] = (int)floor(.5 + frame[ i ] * (float)(1 << 24) / prevGain_Q10[ 1 ] );
        }
    } else {
        for( k = 0; k < psDec->nb_subfr; k += 2 ) {
            lpcnet_plc_update( lpcnet, frame + k * psDec->subfr_length );
        }
    }
}
/* decoder: st->DecControl.enable_deep_plc = st->complexity >= 5; */
```

## zstd-059 — Move large temporaries off the stack into caller-supplied scratch

### CMSIS-DSP e45dc7c2 2021-11-15 · `Source/MatrixFunctions/arm_mat_mult_opt_q31.c` · `arm_mat_mult_opt_q31`
Signal: a function that declares a variable-length local array sized from its input dimensions to hold an intermediate copy of the data.
Source: https://github.com/ARM-software/CMSIS-DSP/commit/e45dc7c2 (Apache-2.0)
Before:
```c
arm_status arm_mat_mult_q31(
    const arm_matrix_instance_q31 * pSrcA,
    const arm_matrix_instance_q31 * pSrcB,
    arm_matrix_instance_q31 * pDst)
{
    q31_t  State[numRowsB * numColsB * 1];
    q31_t *pSrcBT = State;
    /* ... */
    arm_mat_trans_q31(pSrcB, &BT);
    /* ... 2x2 blocked multiply ... */
}
```
After:
```c
arm_status arm_mat_mult_opt_q31(
  const arm_matrix_instance_q31 * pSrcA,
  const arm_matrix_instance_q31 * pSrcB,
        arm_matrix_instance_q31 * pDst,
        q31_t *pState)
{
    q31_t *pSrcBT = pState;
    /* ... */
    arm_mat_trans_q31(pSrcB, &BT);
    /* ... 2x2 blocked multiply ... */
}
```
