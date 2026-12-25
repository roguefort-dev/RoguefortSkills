# Problems: networking (22)

Format: `page | problem`. The page is ../<page>.md.

- a-part-for-every-other-node | Each of many nodes has a part of its data for every other node; exchange all parts.
- broken-transfer-of-a-large-file | A long transfer breaks before its end and must be finished.
- choices-offered-in-the-first-message | A client sends key shares in its first message without knowing which kind of key exchange the server will choose; a missing share costs one more round trip.
- chunks-that-end-inside-a-character | Decode a stream of UTF-8 to 16-bit units, when the chunks can end inside a character.
- key-to-server-mapping | Send each key to one of n servers so that few keys move when a server is added.
- line-of-texts-and-numbers | Append a line made of a few texts and numbers to an output buffer.
- next-stream-that-may-send | Choose which of many weighted streams on one connection may send the next piece.
- next-symbol-of-a-prefix-code | Decode the symbols of a prefix code (Huffman code) with codes of up to 11 bits.
- one-question-to-several-sources | Ask three distant services the same question.
- one-way-stream-of-small-writes | Send a stream of small writes over a connection without waiting for answers.
- pace-a-sender | Decide for each message whether a sender may send now, so that it keeps to a rate with short bursts.
- parts-of-a-flight-that-get-lost | Send a group of packets and repeat what gets lost until the answer comes.
- reads-for-a-server-with-an-empty-cache | Spread reads over servers that hold the same data, when one of them has just started and its cache is empty.
- refused-connection-on-this-machine | Find out that nobody listens on a port of the same machine.
- reply-to-a-batch-of-requests | Tell a client which requests of a batch have failed: write the reply and read it.
- requests-allowed-by-several-copies | Several copies of the data each decide alone whether a request over the limit is accepted; work is wasted if only some of them accept it.
- requests-allowed-per-key | Allow each key a given number of requests per second and reject the rest.
- requests-over-kept-connections | Send many small requests to a service on the same machine and read the answers.
- small-requests-over-tcp | Send a small request with a header and a body over a connection and wait for its answer.
- split-line-into-fields | Split a line of text at its spaces and use the first two fields, or all of them.
- text-message-assembly | Build a text message from a status line, header fields and a body, and send it.
- weighted-target-pick | Pick the next target of a list again and again, each in proportion to its weight.

Pages in other lists that use a technique of this lens: attempts-that-may-never-succeed, bodies-that-may-not-shrink, buffers-of-waiting-connections, burst-flush-limit, chains-that-may-be-hostile, codes-of-zeros-and-low-bits-read, common-versions-over-a-network, constant-for-a-long-modulus, count-in-many-threads, csv-block-to-columns, equality-of-secret-bytes, expired-hot-key, files-below-a-remote-folder, first-loads-into-a-new-map, join-constant-and-column-texts, messages-cut-by-reads, messages-of-a-handshake-in-packets, messages-of-several-threads-on-one-connection, numbers-from-a-buffered-stream, one-small-file-of-a-remote-archive, own-file-read-back, parts-of-a-message-in-any-order, parts-of-a-remote-file-with-an-index, pool-for-each-request, record-behind-a-length-in-seven-bit-groups, record-behind-its-length, records-a-short-jump-apart, reply-with-its-length-in-front, send-a-reply-of-many-pieces, server-for-the-next-request, single-loads-of-a-slow-source, small-machine-with-calls-and-fields, threads-share-computed-tiles, two-copies-that-differ-a-little, value-in-a-short-list-of-long-strings
