# Problems: signal-processing (12)

Format: `page | problem | search words`. The page is ../<page>.md.

- corner-of-a-transform | Transform a block of samples, keep the corner with the low frequencies, and measure the energy of the part that is dropped. | transpose, dct
- corner-of-a-transform-without-energy | Transform a block of samples and keep only the corner with the low frequencies. | dct, pruned, partial transform, frequency
- inverse-transform-of-few-numbers | Run the inverse cosine transform of blocks when the place of the last number that is not zero is known, and most blocks hold only a few. | idct, dc only, end of block, sparse, dav1d
- length-of-transform-blocks | Run a long symmetric filter over two channels of sound. | fir, fft, convolution, overlap-save
- levels-of-a-few-frequencies | Find how strong each of a few known frequencies is in a block of real samples. | goertzel, dft, frequency, sine, tone detection
- long-response-under-a-deadline | Run a signal through a long response in blocks of 64 samples; each block must be ready in time. | partitioned convolution, reverb, overlap-save, real-time
- models-of-every-size | Predictors with 1, 2, 3 ... up to n coefficients are all wanted, each with its error. | levinson, lpc, autocorrelation, linear prediction, recursion
- order-of-the-steps-of-a-transform | Work out a Fourier transform whose length is a power of two. | fft, radix-4, split radix, twiddle, recursion
- polynomial-fitted-to-each-window | Smooth values by fitting a polynomial to each window by least squares and taking its value in the middle. | savitzky-golay, convolution, fir, symmetric, coefficient
- rate-lowered-by-a-large-factor | Lower the sample rate by a whole factor of 4 to 64 without folding high tones back. | decimation, polyphase, cic, fir, half-band
- rate-raised-by-a-power-of-two | Raise the sample rate by 4, 8 or 32. | oversampling, half-band, polyphase, upsample, interpolation
- sum-over-a-sparse-block | Add up the absolute values of a block in which only the first diagonals hold anything. | satd, hadamard, dct

Pages in other lists that use a technique of this lens: 34. The lines of ../../index/signal-processing.md name them.
