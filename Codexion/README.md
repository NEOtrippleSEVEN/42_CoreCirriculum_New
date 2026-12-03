*This project has been created as part of the 42 curriculum by kmurched.*

# Codexion

## Description

Codexion is a concurrency simulation written in C with POSIX threads.
`N` coders sit in a circle around a shared quantum compiler, with one USB
dongle between each pair of neighbours (so `N` dongles in total). To compile, a
coder must hold **both** adjacent dongles. Each coder repeats the cycle
**compile → debug → refactor**.

A coder *burns out* if they have not **started** compiling within
`time_to_burnout` ms of their previous compile start (or of the start of the
simulation). The simulation ends when a coder burns out, or when every coder has
compiled at least `number_of_compiles_required` times.

The difficulty is to share the dongles so that there is no deadlock, no
starvation, arbitration is fair (FIFO or EDF), each released dongle respects
a cooldown, and a burnout is detected and printed within 10 ms.

## Instructions

### Build

```sh
make        # builds ./codexion
make clean  # removes object files
make fclean # removes object files and the binary
make re     # full rebuild
```

The project compiles with `cc -Wall -Wextra -Werror -pthread`.

### Run

```sh
./codexion number_of_coders time_to_burnout time_to_compile time_to_debug \
           time_to_refactor number_of_compiles_required dongle_cooldown scheduler
```

| Argument | Meaning |
|---|---|
| `number_of_coders` | number of coders (and dongles), > 0 |
| `time_to_burnout` | ms a coder may go without starting a compile, > 0 |
| `time_to_compile` | ms spent compiling (holding 2 dongles), > 0 |
| `time_to_debug` | ms spent debugging, > 0 |
| `time_to_refactor` | ms spent refactoring, > 0 |
| `number_of_compiles_required` | the simulation stops once every coder reaches this count |
| `dongle_cooldown` | ms a dongle stays unavailable after being released |
| `scheduler` | exactly `fifo` or `edf` |

Invalid input (wrong argument count, negative numbers, non-integers, a scheduler
other than `fifo`/`edf`) prints `Error: ...` on stderr and exits with status 1.

### Examples

```sh
./codexion 4 800 200 200 200 5 0 fifo     # nobody burns out
./codexion 5 800 200 200 200 5 0 edf      # nobody burns out
./codexion 4 1000 200 100 100 5 50 fifo   # with a 50 ms dongle cooldown
./codexion 1 800 200 200 200 5 0 fifo     # one dongle only -> "800 1 burned out"
./codexion 4 310 200 100 100 5 0 fifo     # infeasible -> a coder burns out
```

Output format, one line per state change:

```
timestamp_in_ms X has taken a dongle
timestamp_in_ms X is compiling
timestamp_in_ms X is debugging
timestamp_in_ms X is refactoring
timestamp_in_ms X burned out
```

### Project layout

```
includes/      header.h (prototypes), struct.h (data structures)
main.c         thread creation / join
src/parsing    argument validation
src/init       allocation and mutex / condition-variable init
src/queue      binary heap (priority queue) + FIFO / EDF comparators
src/dongles    acquiring and releasing dongles
src/threads    coder routine and monitor routine
utils/         time, logging, cleanup, small string helpers
```

## Blocking cases handled

### Deadlock (Coffman's conditions)

A deadlock needs all four Coffman conditions at the same time: mutual
exclusion, **hold-and-wait**, no preemption and circular wait. Breaking any one
of them is enough. This solution breaks **hold-and-wait**:

- A coder takes its two dongles **in one step** (`try_take_both` in
  `src/dongles/acquire_dongle.c`). It locks both dongle mutexes, checks both
  dongles, and either takes both or takes nothing.
- So a coder never holds one dongle while waiting for the other. A dongle is
  only ever held by a coder who is compiling, and compiling always ends.
- The two mutexes are always locked in the same global order (lower dongle
  index first, `get_dongle_order`), so the mutexes themselves cannot deadlock
  either.

### Starvation and fairness

Every dongle owns a **wait queue** implemented as a binary min-heap
(`src/queue/heap.c`, `src/queue/queue.c`). When a coder wants to compile, it
puts **one** request (same deadline, same arrival number) in the queues of
**both** its dongles (`request_dongles`). The heap order is:

- `fifo`: arrival order, from a global, mutex-protected counter.
- `edf`: `deadline = last_compile_start + time_to_burnout`; the coder closest to
  burnout is first. On equal deadlines the arrival order is the tie-breaker, so
  the order is always deterministic.

A coder may take a dongle when it is free, cooled down, **and** either:

1. its request is at the **top of that dongle's heap**, or
2. the coder at the top cannot miss its deadline because of it: the top's
   deadline is later than `now + time_to_compile + dongle_cooldown`
   (`may_take`).

Rule 1 is the arbitration the subject asks for. Rule 2 only lends a dongle that
would otherwise sit idle (the top coder is still waiting for its *other*
dongle), and only when the top coder still has time. This prevents convoys
where everyone waits behind one blocked coder.

Because a request sits in both queues from the start, an urgent coder is
already ahead in the queue of every dongle it needs. A neighbour with a later
deadline cannot take a shared dongle from it while it waits for its other
dongle. This is what guarantees liveness under `edf`. For example, with
`3 700 200 100 100 ...`, only one coder can compile at a time, and the coders
take turns every 600 ms without anyone burning out.

### Dongle cooldown

On release, a dongle stores `last_release_ms`, and it cannot be taken before
`last_release_ms + dongle_cooldown`. A coder waiting only for the cooldown
sleeps with `pthread_cond_timedwait` until exactly that time (no busy waiting),
then checks again.

### Single coder

With one coder there is a single dongle, so compiling is impossible. The coder
takes the dongle, logs it, and waits until the monitor reports the burnout
(`lonely_coder`).

### Precise burnout detection

A dedicated monitor thread (`src/threads/monitor.c`) checks every coder about
every 1 ms. For each coder, it copies `last_compile_ms` and `compiles_done` while
holding that coder's mutex, then decides. On burnout it prints the message and
sets `running = false` in one critical section, which keeps the log well within
the 10 ms limit.

### Clean shutdown

When the simulation stops, the monitor broadcasts on every dongle's condition
variable (`wake_all`). Waiting coders wake up, see `running == false`, remove
their request from both heaps (`cancel_requests`) and exit. A coder that was
compiling releases its dongles. `ft_usleep` sleeps in small steps and stops as soon as the simulation
ends. All threads are joined, then every mutex, condition variable and heap
array is destroyed or freed (verified with valgrind: 0 bytes in use at exit).

### Log serialization

All output goes through `log_action`, protected by `log_mutex`. Once the
simulation is stopped, nothing more is printed, so no state message can appear
after `burned out`.

## Thread synchronization mechanisms

| Primitive | Protects | Used by |
|---|---|---|
| `dongle.mutex` (`pthread_mutex_t`) | `available`, `last_release_ms`, the dongle's wait heap | coders acquiring and releasing that dongle |
| `dongle.cond` (`pthread_cond_t`) | "dongle state changed" events | `pthread_cond_wait` / `timedwait` in `wait_turn`, `pthread_cond_broadcast` in `release_dongle` and `wake_all` |
| `coder.mutex` | `last_compile_ms`, `compiles_done` | the coder writes them, the monitor reads them |
| `sim_mutex` | `running` | `is_running()` everywhere; written by the monitor |
| `log_mutex` | `stdout` | `log_action`, `handle_burnout` |
| `counter_mutex` | `request_counter` (arrival order) | `request_dongles` |

### How race conditions are prevented

- **Two coders taking the same dongle:** the checks ("may I take it, is it
  free, is the cooldown over?") and the update `available = false` happen while
  holding the mutexes of **both** dongles, so checking and taking happen as one
  step.
- **Coder ↔ monitor:** the coder updates `last_compile_ms` under
  `coder.mutex` *before* logging `is compiling`. The monitor reads it under the
  same mutex, so it never sees a half-written value.
- **Stop flag:** `running` is only read through `is_running()` and written under
  `sim_mutex`. A waiting coder cannot miss the stop signal, because the
  monitor broadcasts on each dongle's condition variable **while holding that
  dongle's mutex**.
- **Lock ordering:** when several locks are held at once, the order is always
  the same: lower-index `dongle.mutex` → higher-index `dongle.mutex` →
  `sim_mutex`, and `log_mutex` → `sim_mutex`. `counter_mutex` and `coder.mutex`
  are always taken alone. With a fixed order, the locks themselves cannot
  deadlock.

The implementation was checked with `valgrind --tool=helgrind` and
`valgrind --tool=drd` (0 errors).

## Resources

- `man pthread_create`, `pthread_mutex_lock`, `pthread_cond_wait`,
  `pthread_cond_timedwait`, `gettimeofday`
- *The Little Book of Semaphores* by Allen B. Downey, chapter on the Dining
  Philosophers
- E. G. Coffman, M. Elphick, A. Shoshani, *System Deadlocks* (1971): the four
  necessary conditions for deadlock
- Earliest Deadline First scheduling: https://en.wikipedia.org/wiki/Earliest_deadline_first_scheduling
- Binary heap: https://en.wikipedia.org/wiki/Binary_heap
- POSIX Threads Programming (LLNL): https://hpc-llnl.github.io/tutorials/posix/

### Use of AI

An AI assistant (Claude) was used as a reviewer and pair programmer for:

- reviewing the project against the subject (Makefile, headers, missing
  requirements);
- fixing the Makefile and the header files (a circular include, `static`
  prototypes in a header, mismatched prototypes);
- finding and fixing compile errors and runtime bugs (dongle acquisition, the
  monitor loops, and starvation under `edf`, which led to the "take both
  dongles at once" design and the lending rule);
- converting the wait queue from a sorted linked list into a binary heap;
- fixing Norm formatting and writing the first draft of this README.

Every change was reviewed, tested (functional runs, valgrind, helgrind, drd) and
understood before being kept.
