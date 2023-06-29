import uhd
import numpy as np
from matplotlib import pyplot as plt
# test 
#some parameters
n_fft = 1024
sample_rate = 7.68e6
length_sec = 5
max_samples = length_sec*sample_rate

# set up the USRP
usrp=uhd.usrp.MultiUSRP("type=b200") #("addr=192.168.80.55")

usrp.set_rx_rate(sample_rate)
usrp.set_rx_freq(uhd.types.TuneRequest(3.995e9))
usrp.set_rx_gain(60)

#set up the streamer
st_args = uhd.usrp.StreamArgs("fc32", "sc16")
st_args.channels = [0]
streamer = usrp.get_rx_stream(st_args)

#set up stream command
num_samps = n_fft #streamer.get_max_num_samps()
stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.start_cont)
stream_cmd.stream_now = True
stream_cmd.num_samps = num_samps

#issue stream command
streamer.issue_stream_cmd(stream_cmd)

#receive the data from the USRP buffer
recv_buffer = np.zeros((1,num_samps), dtype=np.complex64)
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
    print(recv_buffer)
    print(np.shape(recv_buffer))

plt.plot(np.arange(1024), recv_buffer[0])
plt.show()

stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.stop_cont)
streamer.issue_stream_cmd(stream_cmd)
    
while streamer.recv(recv_buffer, metadata):
    pass

streamer = None

