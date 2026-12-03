# GET_NEXT_LINE COMPREHENSIVE TESTER

This is a professional-grade tester for the 42 school get_next_line project, created based on research from popular testers including:
- Tripouille/gnlTester
- gnl-station-tester  
- 42cursus_gnl_tests
- Various 42 student implementations

## Features

✅ **Comprehensive Test Coverage:**
- Basic functionality (single/multiple lines, empty files)
- Edge cases (only newlines, very long lines, alternating patterns)
- Buffer size stress tests
- Invalid file descriptor handling
- Memory leak detection
- Multiple file descriptor handling (BONUS)

✅ **Color-Coded Output:**
- Green ✓ for passing tests
- Red ✗ for failing tests
- Clear summary statistics

✅ **Memory Leak Testing:**
- Stress tests with 1000+ iterations
- Compatible with valgrind
- Tests for proper freeing

## Files

- `intensive_tester.c` - Main mandatory part tester
- `bonus_tester.c` - Multiple file descriptor tester (BONUS)
- `README.md` - This file

## Compilation

### Mandatory Part

```bash
# Test with BUFFER_SIZE=42 (default)
gcc -Wall -Wextra -Werror -D BUFFER_SIZE=42 \
    get_next_line.c get_next_line_utils.c intensive_tester.c \
    -o tester

# Test with BUFFER_SIZE=1 (extreme case)
gcc -Wall -Wextra -Werror -D BUFFER_SIZE=1 \
    get_next_line.c get_next_line_utils.c intensive_tester.c \
    -o tester_bs1

# Test with BUFFER_SIZE=10000 (large buffer)
gcc -Wall -Wextra -Werror -D BUFFER_SIZE=10000 \
    get_next_line.c get_next_line_utils.c intensive_tester.c \
    -o tester_bs10000
```

### Bonus Part

```bash
gcc -Wall -Wextra -Werror -D BUFFER_SIZE=42 \
    get_next_line_bonus.c get_next_line_utils_bonus.c bonus_tester.c \
    -o bonus_tester
```

## Running Tests

### Basic Testing

```bash
./tester
```

### Memory Leak Testing (RECOMMENDED)

```bash
# On Linux with valgrind:
valgrind --leak-check=full --show-leak-kinds=all --track-origins=yes ./tester

# On macOS with leaks:
leaks -atExit -- ./tester
```

### Test Different Buffer Sizes

```bash
./tester          # BUFFER_SIZE=42
./tester_bs1      # BUFFER_SIZE=1
./tester_bs10000  # BUFFER_SIZE=10000
```

### Bonus Tests

```bash
./bonus_tester
```

## Test Categories

### 1. Basic Tests
- Single line with newline
- Single line without newline
- Multiple lines
- Empty file
- NULL return after EOF

### 2. Edge Cases
- File with only newlines (`\n\n\n`)
- Very long lines (10,000 characters)
- Alternating empty and full lines
- Single character per line

### 3. Buffer Size Tests
- Lines longer than BUFFER_SIZE
- Lines shorter than BUFFER_SIZE
- Lines exactly equal to BUFFER_SIZE
- Multiple small reads

### 4. Invalid FD Tests
- Negative file descriptor (`fd = -1`)
- Non-existent file descriptor (`fd = 99999`)
- Closed file descriptor
- Returns NULL for all invalid cases

### 5. Memory Stress Test
- 1,000 total reads (10 iterations × 100 lines)
- Verifies no memory leaks
- Tests proper free() calls

### 6. Bonus: Multiple FDs
- Two files alternating reads
- Three files round-robin
- 10 files simultaneously
- Maintains separate read positions

## Expected Behavior

### Return Values
- **Line with `\n`**: When line ends with newline
- **Line without `\n`**: When EOF reached without newline
- **NULL**: When nothing left to read or error occurs

### Memory Management
- Caller must `free()` returned lines
- No memory leaks on normal operation
- No memory leaks on error conditions
- Static variables properly managed

### Multiple FDs (Bonus)
- Each FD maintains independent read position
- Can alternate between FDs without losing state
- Works with up to 4096+ file descriptors (system limit)

## Common Issues & Solutions

### Issue: Tests fail with BUFFER_SIZE=1
**Solution:** Your implementation must handle single-byte reads correctly. Check leftover management.

### Issue: Memory leaks detected
**Solution:** 
- Free all allocated memory before returning NULL on errors
- Free leftover static data when EOF is reached
- Don't forget to free intermediate allocations

### Issue: Bonus tests fail  
**Solution:**
- Use array of static variables: `static char *leftover[4096];`
- Index by file descriptor: `leftover[fd]`
- Validate `fd >= 0 && fd < 4096`

### Issue: Very long lines cause crashes
**Solution:** Use dynamic allocation, not fixed-size buffers

## Performance Notes

From research, typical performance characteristics:
- **BUFFER_SIZE = 1**: Slow but tests edge cases
- **BUFFER_SIZE = 42**: Good for development
- **BUFFER_SIZE = 4096**: Optimal for most files
- **BUFFER_SIZE = 10000+**: Faster but more memory

## Valgrind Clean Output Example

```
==12345== HEAP SUMMARY:
==12345==     in use at exit: 0 bytes in 0 blocks
==12345==   total heap usage: X allocs, X frees, Y bytes allocated
==12345== 
==12345== All heap blocks were freed -- no leaks are possible
```

## Credits

Test cases and methodology inspired by:
- Tripouille's gnlTester
- kodpe's gnl-station-tester
- mrjvs's 42cursus_gnl_tests
- 42 student community (mcombeau, jdecorte-be, and others)

## Contributing

Found a bug or edge case not covered? Feel free to add more tests!

## License

Free to use for 42 students. Good luck! 🚀
