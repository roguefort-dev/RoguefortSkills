"""Language-neutral code normalisation.

A small lexer that works on C-family and script-family syntax alike (C, C++,
C#, Java, JS/TS, Go, Rust, Python). It removes what varies between projects
and keeps what carries the shape of the code:

  comments            removed
  string literals     -> "s"
  numbers             0, 1, 2 kept; everything else -> N
  keywords            kept (union over the supported languages)
  well-known names    kept (libc, math, intrinsics prefixes, common container methods)
  other identifiers   renamed in order of first appearance: a callee -> f1, f2..., a
                      member after . or -> -> m1, m2..., anything else -> v1, v2...

Modes:
  'rename'   as above
  'strip'    comments and string contents removed, identifiers left alone
"""
import re

KEYWORDS = set('''
if else for while do switch case default break continue return goto sizeof typedef struct union enum static const
volatile extern inline register unsigned signed void char short int long float double bool auto restrict
class public private protected virtual override template typename namespace using new delete try catch throw
this nullptr true false null undefined operator friend constexpr noexcept
function var let const async await yield of in instanceof typeof import export from extends implements interface
type readonly number string boolean any never unknown as is
def lambda pass None True False and or not elif with except finally raise self
fn mut impl trait pub use mod match loop ref move unsafe where dyn crate
func package go defer chan map range select var
foreach lock out params abstract sealed internal
include define ifdef ifndef endif elif pragma defined undef
size_t ssize_t uint8_t uint16_t uint32_t uint64_t int8_t int16_t int32_t int64_t uintptr_t intptr_t ptrdiff_t
u8 u16 u32 u64 i8 i16 i32 i64 f32 f64 usize isize NULL
'''.split())

KNOWN = set('''
malloc calloc realloc free alloca memcpy memmove memset memcmp memchr strlen strcpy strncpy strcat strncat strcmp
strncmp strchr strrchr strstr strdup strndup strtol strtoul strtod atoi atof sprintf snprintf vsnprintf printf fprintf
sscanf fopen fclose fread fwrite fgets fputs fflush read write open close send recv sendmsg recvmsg writev readv
select poll epoll_wait epoll_ctl kqueue kevent accept connect socket bind listen getaddrinfo gettimeofday
clock_gettime time qsort bsearch abs fabs fabsf sqrt sqrtf sin sinf cos cosf tan tanf atan atan2 atan2f exp expf
log logf log2 log10 pow powf floor floorf ceil ceilf round roundf lrint lrintf fmod fmodf cexp cexpf cabs cabsf
conj conjf creal crealf cimag cimagf isnan isinf
pthread_mutex_lock pthread_mutex_unlock mmap munmap madvise assert likely unlikely __builtin_expect
__builtin_prefetch tolower toupper isdigit isalpha isspace
push pop shift unshift slice splice concat join map filter reduce forEach indexOf includes find findIndex some
every sort reverse keys values entries length size get set has add delete clear append extend insert remove
push_back emplace_back reserve resize begin end erase at front back data substr substring split trim replace
toString parseInt parseFloat JSON stringify parse Math Object Array Map Set String Number Promise Date now
Float32Array Float64Array Int32Array Uint8Array Uint32Array ArrayBuffer
min max len str int float list dict tuple range enumerate zip sum sorted print
setTimeout setInterval requestAnimationFrame addEventListener querySelector getElementById createElement
'''.split())

KEEP_PREFIX = re.compile(r'^(_mm\d*_|__m\d+|v[a-z0-9]+q?_[a-z]\d+$|svfloat|sv[a-z]+_|vec_|arm_)')

TOKEN = re.compile(r'''
    (?P<lc>//[^\n]*|\#(?!\s*(?:include|define|if|ifdef|ifndef|else|elif|endif|pragma))[^\n]*(?=\n)) |
    (?P<bc>/\*.*?\*/) |
    (?P<str>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`) |
    (?P<num>\b(?:0[xX][0-9a-fA-F]+|\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+)[uUlLfF]*\b) |
    (?P<id>[A-Za-z_$][A-Za-z0-9_$]*) |
    (?P<ws>\s+) |
    (?P<op>->|=>|::|\+\+|--|<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|.)
''', re.X | re.S)


def tokens(code):
    for m in TOKEN.finditer(code):
        yield m.lastgroup, m.group()


def normalize(code, mode='rename'):
    out = []
    names = {}
    counts = {'f': 0, 'm': 0, 'v': 0}
    toks = [(k, t) for k, t in tokens(code) if k not in ('lc', 'bc')]
    prev_sig = ''
    for i, (kind, tok) in enumerate(toks):
        if kind == 'ws':
            out.append('\n' if '\n' in tok else ' ')
            continue
        if kind == 'str':
            out.append('"s"')
        elif kind == 'num':
            out.append(tok if mode == 'strip' or re.fullmatch(r'[0-2](?:\.0)?[uUlLfF]*', tok) else 'N')
        elif kind == 'id' and mode == 'rename':
            if tok in KEYWORDS or tok in KNOWN or KEEP_PREFIX.match(tok):
                out.append(tok)
            else:
                nxt = next((t for k, t in toks[i + 1:i + 3] if k != 'ws'), '')
                cls = 'f' if nxt == '(' else 'm' if prev_sig in ('.', '->') else 'v'
                key = (cls, tok)
                if key not in names:
                    counts[cls] += 1
                    names[key] = f'{cls}{counts[cls]}'
                out.append(names[key])
        else:
            out.append(tok)
        prev_sig = tok
    text = ''.join(out)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r' ?\n[ \n]*', '\n', text)
    return text.strip()


if __name__ == '__main__':
    import sys
    print(normalize(sys.stdin.read(), sys.argv[1] if len(sys.argv) > 1 else 'rename'))
