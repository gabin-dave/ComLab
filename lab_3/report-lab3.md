To transmit digital data, we first produce some from the UTF-8 encoding of a string, this will be our source coding.

We then do symbol mapping with two symbols (BPSK), and add space between symbols to avoid intersymbol interference (ISI). We then convolute the obtained signal with the pulse-shaping function, which here is a root-raised cosine filter. The final obtained signal is the one that we transmit.


At the receiver's side, we apply the Mueller-Mueller algorithm to perform the frequency synchronization (no need to apply a matched filter as the algorithm will by itself search for the maxima of the received signal and perform a sort of matched filter on its own). Ahead of applying the algorithm, we perform a polynomial interpolation of the signal in order to address fractional time delay impairment.

Hereafter, the signal should normally be zero-centered in its frequency domain. But it is often not the case because of channel impairments that causes a frequency shift. That is why we first apply a coarse frequency synchronization, by looking at the offset to zero of the peak of the function in the frequency domain, and correct the signal accordingly. We then compute a finer frequency synchronization using the Costas loop.

At the end, we have our binary signal in which we want to detect the beginning of the message. We search for the known preamble of the message with `numpy.correlate`, and the following bits will correspond to the beginning of the message.


Unfortunately, we were not able to test our code in real conditions with another group.
