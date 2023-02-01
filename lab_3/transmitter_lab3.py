import numpy as np
from scipy import signal
import uhd

sps = 8 #samples per symbol
fs = 3.995e9 # assume our sample rate is 1 MHz
fo = 100 # simulate freq offset
Ts = 1/fs # calc sample period

rate = 7.68e6
freq = 3.995e9
gain = 80
channels=(0,)


msg = 'Hello World'.encode('utf-8')
bits = np.unpackbits(np.frombuffer(msg,dtype='uint8'))

preamble = np.array([1,1,1,0,0,0,1,0,0,1,0])
preamble2 = np.concatenate((preamble,preamble))

data = np.concatenate((preamble2,bits))
num_symbols = len(data)

# Spacing symbols
x = np.array([])
for bit in data:
    pulse = np.zeros(sps)
    pulse[0] = bit*2-1 # set the first value to either a 1 or -1
    x = np.concatenate((x, pulse)) # add the 8 samples to the signal


# Create our raised-cosine filter
num_taps = num_symbols
beta = 0.35
Ts = sps/sample_rate 
t = np.arange(-50, 51)
h = np.sinc(t/Ts) * np.cos(np.pi*beta*t/Ts) / (1 - (2*beta*t/Ts)**2)

# Shaping our signal with the precedent filter
x_shaped = np.convolve(x, h)


# Communicating the last signal

num_samps = len(x_shaped)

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

signal_c64 = x_shaped.astype(dtype=np.complex64,order='C')

plt.plot(x, signal_c64.real)

#send the data from the USRP buffer
#tx_buffer = np.zeros((1, num_samps), dtype=np.complex64)
count=0
while True:
    try:
        streamer.send(signal_c64,tx_metadata)
        tx_metadata.start_of_burst = 0
        tx_metadata.end_of_burst = 0
        count = count+1
    except KeyboardInterrupt:
        print("Bye")
        break
    
plt.show()
tx_metadata.end_of_burst = 1
streamer.send(signal_c64,tx_metadata)
