# Method called on an object

Problem: An interpreter calls a method of an object with a few arguments.

Search words: calling convention, method call

## Versions

- **A**: an object is made that holds the function and its receiver, and the arguments go into a new list
- **B** `cpython-123`: the object is made, but the arguments are passed as an address and a number
- **C** `cpython-123` + `seastar-044`: the same, and the object comes from a list of free ones
- **D** `cpython-123` + `h2o-055`: the same, and the object lies in a place of the caller
- **E** `luajit-083`: one combined instruction finds the function and calls it with the receiver, without the object; the arguments still go into a list
- **F** `luajit-083` + `cpython-123`: the combined instruction, and the arguments by address and number

## Go straight to

- size: any: **F** (`luajit-083` + `cpython-123`). Gain over A 4.8-5.4x, B 3.3-3.8x, C 1.14-1.15x, D 1.19-1.21x, E 2.6-3.1x.

## Notes

- See the path `method-of-an-object-by-class-and-name` if finding the function takes the time.
- If the method is stored or passed on instead of called, the object is still needed.
- The callee must not keep the address of the arguments after it returns.
- A plain function that is stored in the object itself is called without the receiver: the combined instruction must tell the two apart.
