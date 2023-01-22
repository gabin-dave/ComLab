import uhd
import numpy as np
from matplotlib import pyplot as plt

WAVEFORMS = {
    "sine": lambda n, tone_offset, rate: np.exp(n * 2j * np.pi * tone_offset / rate),
    "square": lambda n, tone_offset, rate: np.sign(WAVEFORMS["sine"](n, tone_offset, rate)),
    "const": lambda n, tone_offset, rate: np.tile(1 + 1j,np.shape(n)),
    "ramp": lambda n, tone_offset, rate: 2*(n*(tone_offset/rate) - np.floor(0.5 + n*(tone_offset/rate)))
}

rate = 7.68e6
wave_freq = 1e6
ampl = 0.5
duration = 60
freq = 3.995e9
gain = 80
channels=(0,)
num_samps = 1000000 

x = np.arange(num_samps)

usrp=uhd.usrp.MultiUSRP("type=b200") #("addr=192.168.80.55")

usrp.set_tx_rate(rate)
usrp.set_tx_freq(uhd.types.TuneRequest(freq))
usrp.set_tx_gain(gain)

#set up the streamer
st_args = uhd.usrp.StreamArgs("fc32", "sc16")
st_args.channels = [0]
streamer = usrp.get_tx_stream(st_args)

#set up stream command
tx_metadata = uhd.types.TXMetadata()
tx_metadata.has_time_spec = 0
tx_metadata.start_of_burst = 1
tx_metadata.end_of_burst = 1

proto_c128 = ampl*WAVEFORMS['sine'](x,wave_freq,rate)
proto_c64 = proto_c128.astype(dtype=np.complex64,order='C')

plt.plot(x[:1024], proto_c64.real[:1024])

#send the data from the USRP buffer
#tx_buffer = np.zeros((1, num_samps), dtype=np.complex64)
count=0
while True:
    try:
        streamer.send(proto_c64,tx_metadata)
        tx_metadata.start_of_burst = 0
        tx_metadata.end_of_burst = 0
        count = count+1
    except KeyboardInterrupt:
        print("Bye")
        break
    
plt.show()
tx_metadata.end_of_burst = 1
streamer.send(proto_c64,tx_metadata)

