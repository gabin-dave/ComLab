When computing the PSD, we observe the big difference between the one of a classical sine function which only has one sinusoidal component, and the one of a square signal which is much more complicated to represent with sines because it requires much more frequencies.

![](psd_sine.png)
*PSD of a received sine wave*

![](psd_square.png)
*PSD of a received square wave*

When receiving the PSD of the smiley signal, we graphically see that the bandwith is of 500 units. A unit corresponds to `sample_rate/n_ftt`, which is 7.5e3 Hz. So the bandwith's value is 7500x500 = 3.75 MHz.
Another group (Bouknana's) made the calculation of the bandwith with the cumulative PSD and the Half-Power bandwidth definition (interval in which the power is at least half of the maximum power) and it gives almost the same result.

![](waterfall_smiley.png)
*Computed waterfall of the smiley*
