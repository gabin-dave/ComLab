We successfully transmitted a sine wave from one device to another, we verified it by plotting the real part of the IQ-data that was transmitted (i.e. the I variable).

![](transmitted_buffer-real.png)
*Real part of the transmitted signal*
test
![](recv_buffer-real.png)
*Real part of the received signal*

We then tried to tune gains to see how they affected the signal (knowing that the previous signal used a TX gain of 80dB and a RX gain of 60dB). The prediction was that a higher TX gain was more important that a higher RX gain, because the transmitted signal should prepondarate the ambient noise; when it is the case, the receiver will correctly receive the signal even if the gain is low provided that the receiver is close enough to the emitter (we didn't have the possibility to test different RX gains at different distances, but that could be a good thing to verify that higher gain improve received signal quality when at higher distance from the emitter).

The transmitted signal is the same as the previous one.

![](received_gain-tx-10-rx-90.png)
*Received signal with tx gain = 10db and rx gain = 90db*

![](received_gain-tx-90-rx-10.png)
*Received signal with tx gain = 90db and rx gain = 10db*

The hypothesis was effectively verified.
