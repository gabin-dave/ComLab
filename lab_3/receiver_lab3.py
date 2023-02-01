import uhd
import numpy as np
from scipy import signal

usrp = uhd.usrp.MultiUSRP()

sps = 8 # samples per symbol
num_samps = 100000
center_freq = 3.995e9 # Hz
sample_rate = 7.68e6 # Hz
gain = 60 # dB


# set up the USRP
usrp=uhd.usrp.MultiUSRP("type=b200") #("addr=192.168.80.55")

usrp.set_rx_rate(sample_rate)
usrp.set_rx_freq(uhd.types.TuneRequest(gain))
usrp.set_rx_gain(gain)

#set up the streamer
st_args = uhd.usrp.StreamArgs("fc32", "sc16")
st_args.channels = [0]
streamer = usrp.get_rx_stream(st_args)

#set up stream command
stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.start_cont)
stream_cmd.stream_now = True
stream_cmd.num_samps = num_samps

#issue stream command
streamer.issue_stream_cmd(stream_cmd)

#receive the data from the USRP buffer
recv_buffer = np.zeros(num_samps, dtype=np.complex64)
metadata = uhd.types.RXMetadata()

total_samples = 0
buffer = []
while total_samples<max_samples:
    # Receive the samples
    recv_samps = streamer.recv(recv_buffer,metadata)
    if metadata.error_code != uhd.types.RXMetadataErrorCode.none:
        print(metadata.strerror())
    if recv_samps<num_samps:
        print("Not all samples received\n") 
    total_samples += recv_samps
    #do something with the recv_buffer
    buffer.append(recv_samps)

stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.stop_cont)
streamer.issue_stream_cmd(stream_cmd)
    
while streamer.recv(recv_buffer, metadata):
    pass

streamer = None


samples = recv_buffer


# Mueller Mueller to synchronize symbols (with interpolation, in order not to rely only on quantization levels)
samples_interpolated = signal.resample_poly(samples, 16, 1)
mu = 0 # initial estimate of phase of sample
out = np.zeros(len(samples) + 10, dtype=np.complex64)
out_rail = np.zeros(len(samples) + 10, dtype=np.complex64) # stores values, each iteration we need the previous 2 values plus current value
i_in = 0 # input samples index
i_out = 2 # output index (let first two outputs be 0)
while i_out < len(samples) and i_in < len(samples):
    out[i_out] = samples_interpolated[i_in*16 + int(mu*16)]
    out_rail[i_out] = int(np.real(out[i_out]) > 0) + 1j*int(np.imag(out[i_out]) > 0)
    x = (out_rail[i_out] - out_rail[i_out-2]) * np.conj(out[i_out-1])
    y = (out[i_out] - out[i_out-2]) * np.conj(out_rail[i_out-1])
    mm_val = np.real(y - x)
    mu += sps + 0.3*mm_val
    i_in += int(np.floor(mu)) # round down to nearest int since we are using it as an index
    mu = mu - np.floor(mu) # remove the integer part of mu
    i_out += 1 # increment output index
out = out[2:i_out] # remove the first two, and anything after i_out (that was never filled out)
samples_synced = out


# Coarse frequency synchronization
samples_cfs = samples_synced**2
psd = np.fft.fftshift(np.abs(np.fft.fft(samples_cfs)))
f = np.linspace(-fs/2.0, fs/2.0, len(psd))
max_freq = f[np.argmax(psd)]/2 # dividing by two because we squared the samples
Ts = 1/fs # calc sample period
t = np.arange(0, Ts*len(samples), Ts) # create time vector
samples_synced = samples_synced * np.exp(-1j*2*np.pi*max_freq*t/2.0), len(psd))


# Fine frequency synchronization using Costas loop
N = len(samples_synced)
phase = 0
freq = 0
# These next two params is what to adjust, to make the feedback loop faster or slower (which impacts stability)
alpha = 0.132
beta = 0.00932
out = np.zeros(N, dtype=np.complex64)
freq_log = []
for i in range(N):
    out[i] = samples_synced[i] * np.exp(-1j*phase) # adjust the input sample by the inverse of the estimated phase offset
    error = np.real(out[i]) * np.imag(out[i]) # This is the error formula for 2nd order Costas Loop (e.g. for BPSK)

    # Advance the loop (recalc phase and freq offset)
    freq += (beta * error)
    freq_log.append(freq * center_freq / (2*np.pi)) # convert from angular velocity to Hz for logging
    phase += freq + (alpha * error)

    # Optional: Adjust phase so its always between 0 and 2pi, recall that phase wraps around every 2pi
    while phase >= 2*np.pi:
        phase -= 2*np.pi
    while phase < 0:
        phase += 2*np.pi


# Frame synchronization
preamble = np.array([1,1,1,0,0,0,1,0,0,1,0])
preamble2 = np.concatenate((preamble,preamble))
corr=np.abs(np.correlate(out,preamble2,'full'))
frame_start = np.argmax(corr)-2*11*sps
print('Detected frame start:', frame_start)

# Demod BPSK
bits_out = (np.real(out) > 0).astype(int) # 1's and 0's

bytes_out = np.packbits(bits_out[frame_start+22:]) # skipping preamble
msg_out = bytes_out.tobytes()
print(msg_out.decode())
