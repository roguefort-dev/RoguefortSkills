# Problems: networking (24)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- a-part-for-every-other-node | Each of many nodes has a part of its data for every other node; exchange all parts. | all-to-all, transpose
- broken-transfer-of-a-large-file | A long transfer breaks before its end and must be finished. | resume, retry, checkpoint, range request
- choices-offered-in-the-first-message | A client sends key shares in its first message without knowing which kind of key exchange the server will choose; a missing share costs one more round trip. | tls, handshake, hello retry
- chunks-that-end-inside-a-character | Decode a stream of UTF-8 to 16-bit units, when the chunks can end inside a character. | ascii, transcode
- key-to-server-mapping | Send each key to one of n servers so that few keys move when a server is added. | consistent hashing, jump hash, rendezvous, sharding
- large-item-sent-in-small-pieces | Send a large item as packets of limited size: it passes several stages, and each packet needs a header and its part of the data. | segmentation, gso, tso, fragmentation, scatter-gather
- line-of-texts-and-numbers | Append a line made of a few texts and numbers to an output buffer. | format string, itoa, printf, snprintf
- next-stream-that-may-send | Choose which of many weighted streams on one connection may send the next piece. | http/2, priority, weighted fair, scheduler
- next-symbol-of-a-prefix-code | Decode the symbols of a prefix code (Huffman code) with codes of up to 11 bits. | bit reader
- one-question-to-several-sources | Ask three distant services the same question. | parallel requests, round trip, concurrency, fan-out
- one-way-stream-of-small-writes | Send a stream of small writes over a connection without waiting for answers. | pipelining, nagle, tcp, write combining, corking
- pace-a-sender | Decide for each message whether a sender may send now, so that it keeps to a rate with short bursts. | token bucket, gcra, rate limit, throttle, limiter
- parts-of-a-flight-that-get-lost | Send a group of packets and repeat what gets lost until the answer comes. | retransmit, dtls, timeout, handshake, udp
- reads-for-a-server-with-an-empty-cache | Spread reads over servers that hold the same data, when one of them has just started and its cache is empty. | load balancing, two choices, warm up, replica
- refused-connection-on-this-machine | Find out that nobody listens on a port of the same machine. | localhost, socket, loopback
- reply-to-a-batch-of-requests | Tell a client which requests of a batch have failed: write the reply and read it. | error, sparse, protocol, status
- requests-allowed-by-several-copies | Several copies of the data each decide alone whether a request over the limit is accepted; work is wasted if only some of them accept it. | rate limit, quorum, load shedding, replica
- requests-allowed-per-key | Allow each key a given number of requests per second and reject the rest. | rate limit, token bucket, sliding window, throttle, sharded
- requests-of-several-parts-in-a-queue | Requests that consist of several parts (header, data) go through a ring of fixed length, and a request that finds too few free places is dropped. | descriptor ring, scatter gather, indirect descriptor, nic
- requests-over-kept-connections | Send many small requests to a service on the same machine and read the answers. | keep-alive, connection pool, unix socket, tcp, pipelining
- small-requests-over-tcp | Send a small request with a header and a body over a connection and wait for its answer. | nagle, delayed ack, writev, coalesce
- split-line-into-fields | Split a line of text at its spaces and use the first two fields, or all of them. | strtok, memchr, tokenizer, string view
- text-message-assembly | Build a text message from a status line, header fields and a body, and send it. | http, writev, single buffer, format, string builder
- weighted-target-pick | Pick the next target of a list again and again, each in proportion to its weight. | weighted round-robin, alias method, smooth, scheduling

Pages in other lists that use a technique of this lens: 37. The lines of ../../index/networking.md name them.
