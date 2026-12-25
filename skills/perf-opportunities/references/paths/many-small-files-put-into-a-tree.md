# Many small files put into a tree

Problem: Copy a few hundred small files into a new tree of folders.

Search words: copy file, reflink, hard link, directory

## Versions

- **A**: for each file: make its folders, make a temporary folder, copy, rename into place, remove the temporary folder
- **B** `curl-076`: each folder is made only once; still a temporary folder for each file
- **C** `curl-076` + `nginx-141`: a temporary file beside the target instead of a temporary folder
- **D** `curl-076` + `nginx-141` + `nginx-121`: the temporary file is made once and written through its open handle
- **E** `curl-076` + `nginx-141` + `nginx-121` + `haproxy-067` + `redis-084`: the same, with one copy buffer for all files
- **F** `curl-076` + `nginx-141` + `nginx-121` + `haproxy-067` + `redis-084`: the same on 4 threads. Needs several free threads.
- **G** `curl-076`: each folder once; the file is copied straight to its final name. Not if somebody may open a file before the copy has ended, or half a file must not stay behind after a crash.
- **H** `curl-076` + `libuv-088`: each folder once; a hard link instead of a copy. Not if a file may be changed later in one of its places, or the source is on another drive.
- **I** `curl-076`: each folder once; the files are copied straight to their final names on 4 threads. Not if somebody may open a file before the copy has ended, or half a file must not stay behind after a crash. Needs several free threads.

## Go straight to

- size: about 200 files of up to 12 KB: **I** (`curl-076`). Gain over A 5.9-6.1x, B 5.6-5.7x, C 5.1-5.2x, D 4.1-4.2x, E 4.1x, F 2.1-2.3x, G 2.0-2.1x, H 3.8x.
  - If somebody may open a file before the copy has ended, or half a file must not stay behind after a crash: **F** (`curl-076` + `nginx-141` + `nginx-121` + `haproxy-067` + `redis-084`). Gain over A 2.6-2.9x, B 2.4-2.7x, C 2.3-2.4x, D 1.82-1.94x, E 1.78-1.93x, H 1.67-1.79x.
    - On one thread: **D** (`curl-076` + `nginx-141` + `nginx-121`). Gain over A 1.44-1.48x, B 1.34-1.37x, C 1.22-1.25x, E 0.98-1.00x, H 0.91-0.93x.

## Notes

- See the path `pass-file-on` if it is one file, or a few large ones.
- See the path `folder-trees-put-into-a-target` if the file system can clone files or whole folders.
- If a link fails once because the system cannot do it, remember that and copy the rest (`nginx-120`), through a temporary file if others may look.
- Measured on Windows. Virus scanners and the file system take a large part of these times: measure on the system that counts.
- D, E and F write only the bytes. A copy by path also takes over permissions or attributes: set them yourself if they count.
- On the measured system renaming a file takes about as long as copying it, and a link takes longer, for empty files too. This is why the versions without a temporary file are ahead.
- Not exactly the same result: within what others can see while it runs.
