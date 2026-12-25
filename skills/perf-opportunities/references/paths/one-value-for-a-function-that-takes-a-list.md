# One value for a function that takes a list

Problem: A function takes a list, and the caller has one value to pass.

Search words: span, initializer list, singleton, varargs

## Versions

- **A**: a list with room for one value is allocated for the call
- **B** `seastar-054`: the function gets a view (address and length 1) of the value itself

## Go straight to

- size: any: **B** (`seastar-054`). Gain over A 1.80-1.99x.

## Notes

- See the path `value-behind-an-interface-for-one-call` if the function takes a value of any type instead of a list.
- The function must accept a view, and it must not keep it after the call.
