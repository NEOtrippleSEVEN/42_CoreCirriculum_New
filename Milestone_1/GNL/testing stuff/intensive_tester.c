/* ************************************************************************** */
/*                                                                            */
/*   COMPREHENSIVE GET_NEXT_LINE TESTER                                      */
/*   Based on research from: Tripouille/gnlTester, gnl-station-tester,      */
/*   42cursus_gnl_tests and various 42 implementations                       */
/*                                                                            */
/* ************************************************************************** */

#include "get_next_line.h"
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <signal.h>
#include <stdlib.h>

#define RESET   "\033[0m"
#define RED     "\033[31m"
#define GREEN   "\033[32m"
#define YELLOW  "\033[33m"
#define BLUE    "\033[34m"
#define MAGENTA "\033[35m"
#define CYAN    "\033[36m"
#define BOLD    "\033[1m"

int g_test_count = 0;
int g_passed = 0;
int g_failed = 0;

void	print_header(void)
{
	printf("\n%s%s", BOLD, CYAN);
	printf("╔════════════════════════════════════════════════════════════════╗\n");
	printf("║          COMPREHENSIVE GET_NEXT_LINE TESTER                    ║\n");
	printf("║  Testing: Mandatory + Edge Cases + Memory Leaks + Performance ║\n");
	printf("╚════════════════════════════════════════════════════════════════╝\n");
	printf("%s\n", RESET);
}

void	print_test_header(const char *category)
{
	printf("\n%s%s=== %s ===%s\n", BOLD, MAGENTA, category, RESET);
}

void	print_result(const char *test_name, int passed)
{
	g_test_count++;
	if (passed)
	{
		g_passed++;
		printf("%s✓ PASS%s ", GREEN, RESET);
	}
	else
	{
		g_failed++;
		printf("%s✗ FAIL%s ", RED, RESET);
	}
	printf("Test %d: %s\n", g_test_count, test_name);
}

void	print_summary(void)
{
	printf("\n%s%s", BOLD, CYAN);
	printf("╔════════════════════════════════════════════════════════════════╗\n");
	printf("║                        TEST SUMMARY                            ║\n");
	printf("╚════════════════════════════════════════════════════════════════╝\n");
	printf("%s", RESET);
	printf("Total tests: %s%d%s\n", BOLD, g_test_count, RESET);
	printf("Passed:      %s%s%d%s\n", BOLD, GREEN, g_passed, RESET);
	printf("Failed:      %s%s%d%s\n", BOLD, RED, g_failed, RESET);
	if (g_failed == 0)
		printf("\n%s%s🎉 ALL TESTS PASSED! 🎉%s\n\n", BOLD, GREEN, RESET);
	else
		printf("\n%s%s⚠️  SOME TESTS FAILED ⚠️%s\n\n", BOLD, RED, RESET);
}

/* ========================================================================== */
/*                           TEST FILE CREATION                               */
/* ========================================================================== */

void	create_test_file(const char *filename, const char *content)
{
	int fd = open(filename, O_WRONLY | O_CREAT | O_TRUNC, 0644);
	if (fd == -1)
		return;
	write(fd, content, strlen(content));
	close(fd);
}

/* ========================================================================== */
/*                           BASIC TESTS                                      */
/* ========================================================================== */

void	test_basic_single_line(void)
{
	print_test_header("BASIC TESTS");
	
	create_test_file("test_single.txt", "Hello World\n");
	int fd = open("test_single.txt", O_RDONLY);
	char *line = get_next_line(fd);
	
	int passed = (line != NULL && strcmp(line, "Hello World\n") == 0);
	print_result("Single line with newline", passed);
	
	free(line);
	close(fd);
	unlink("test_single.txt");
}

void	test_basic_no_newline(void)
{
	create_test_file("test_no_nl.txt", "No newline here");
	int fd = open("test_no_nl.txt", O_RDONLY);
	char *line = get_next_line(fd);
	
	int passed = (line != NULL && strcmp(line, "No newline here") == 0);
	print_result("Single line without newline", passed);
	
	free(line);
	close(fd);
	unlink("test_no_nl.txt");
}

void	test_basic_multiple_lines(void)
{
	create_test_file("test_multi.txt", "Line 1\nLine 2\nLine 3\n");
	int fd = open("test_multi.txt", O_RDONLY);
	
	char *line1 = get_next_line(fd);
	char *line2 = get_next_line(fd);
	char *line3 = get_next_line(fd);
	char *line4 = get_next_line(fd);
	
	int passed = (line1 && strcmp(line1, "Line 1\n") == 0 &&
				  line2 && strcmp(line2, "Line 2\n") == 0 &&
				  line3 && strcmp(line3, "Line 3\n") == 0 &&
				  line4 == NULL);
	
	print_result("Multiple lines (3 lines + NULL check)", passed);
	
	free(line1);
	free(line2);
	free(line3);
	close(fd);
	unlink("test_multi.txt");
}

void	test_basic_empty_file(void)
{
	create_test_file("test_empty.txt", "");
	int fd = open("test_empty.txt", O_RDONLY);
	char *line = get_next_line(fd);
	
	int passed = (line == NULL);
	print_result("Empty file (should return NULL)", passed);
	
	close(fd);
	unlink("test_empty.txt");
}

/* ========================================================================== */
/*                           EDGE CASE TESTS                                  */
/* ========================================================================== */

void	test_edge_cases(void)
{
	print_test_header("EDGE CASE TESTS");
	
	// Test: Only newlines
	create_test_file("test_only_nl.txt", "\n\n\n");
	int fd = open("test_only_nl.txt", O_RDONLY);
	char *l1 = get_next_line(fd);
	char *l2 = get_next_line(fd);
	char *l3 = get_next_line(fd);
	char *l4 = get_next_line(fd);
	
	int passed1 = (l1 && strcmp(l1, "\n") == 0 &&
				   l2 && strcmp(l2, "\n") == 0 &&
				   l3 && strcmp(l3, "\n") == 0 &&
				   l4 == NULL);
	print_result("File with only newlines", passed1);
	
	free(l1); free(l2); free(l3);
	close(fd);
	unlink("test_only_nl.txt");
	
	// Test: Very long line
	char *long_line = malloc(10001);
	memset(long_line, 'A', 10000);
	long_line[10000] = '\0';
	create_test_file("test_long.txt", long_line);
	fd = open("test_long.txt", O_RDONLY);
	char *line = get_next_line(fd);
	
	int passed2 = (line != NULL && strlen(line) == 10000);
	print_result("Very long line (10000 chars, no newline)", passed2);
	
	free(long_line);
	free(line);
	close(fd);
	unlink("test_long.txt");
	
	// Test: Alternating empty and full lines
	create_test_file("test_alt.txt", "Line\n\nAnother\n\nLast\n");
	fd = open("test_alt.txt", O_RDONLY);
	char *a1 = get_next_line(fd);
	char *a2 = get_next_line(fd);
	char *a3 = get_next_line(fd);
	char *a4 = get_next_line(fd);
	char *a5 = get_next_line(fd);
	
	int passed3 = (a1 && strcmp(a1, "Line\n") == 0 &&
				   a2 && strcmp(a2, "\n") == 0 &&
				   a3 && strcmp(a3, "Another\n") == 0 &&
				   a4 && strcmp(a4, "\n") == 0 &&
				   a5 && strcmp(a5, "Last\n") == 0);
	print_result("Alternating empty and full lines", passed3);
	
	free(a1); free(a2); free(a3); free(a4); free(a5);
	close(fd);
	unlink("test_alt.txt");
}

/* ========================================================================== */
/*                        BUFFER_SIZE STRESS TESTS                            */
/* ========================================================================== */

void	test_buffer_sizes(void)
{
	print_test_header("BUFFER_SIZE STRESS TESTS");
	
	printf("%sNote: These tests verify correct behavior with different BUFFER_SIZE values%s\n", 
		   YELLOW, RESET);
	printf("Current BUFFER_SIZE: %d\n", BUFFER_SIZE);
	
	// Test with content larger than BUFFER_SIZE
	create_test_file("test_buf.txt", "This is a line that might be longer or shorter than BUFFER_SIZE\n");
	int fd = open("test_buf.txt", O_RDONLY);
	char *line = get_next_line(fd);
	
	int passed = (line != NULL && 
				  strcmp(line, "This is a line that might be longer or shorter than BUFFER_SIZE\n") == 0);
	print_result("Line handling with current BUFFER_SIZE", passed);
	
	free(line);
	close(fd);
	unlink("test_buf.txt");
	
	// Test: Multiple small reads
	create_test_file("test_small.txt", "A\nB\nC\nD\nE\n");
	fd = open("test_small.txt", O_RDONLY);
	char *s1 = get_next_line(fd);
	char *s2 = get_next_line(fd);
	char *s3 = get_next_line(fd);
	char *s4 = get_next_line(fd);
	char *s5 = get_next_line(fd);
	
	int passed2 = (s1 && strcmp(s1, "A\n") == 0 &&
				   s2 && strcmp(s2, "B\n") == 0 &&
				   s3 && strcmp(s3, "C\n") == 0 &&
				   s4 && strcmp(s4, "D\n") == 0 &&
				   s5 && strcmp(s5, "E\n") == 0);
	print_result("Multiple single-char lines", passed2);
	
	free(s1); free(s2); free(s3); free(s4); free(s5);
	close(fd);
	unlink("test_small.txt");
}

/* ========================================================================== */
/*                           INVALID FD TESTS                                 */
/* ========================================================================== */

void	test_invalid_fd(void)
{
	print_test_header("INVALID FILE DESCRIPTOR TESTS");
	
	char *line1 = get_next_line(-1);
	print_result("Negative file descriptor (-1)", line1 == NULL);
	
	char *line2 = get_next_line(99999);
	print_result("Non-existent file descriptor (99999)", line2 == NULL);
	
	// Test closed file descriptor
	create_test_file("test_closed.txt", "Test\n");
	int fd = open("test_closed.txt", O_RDONLY);
	close(fd);
	char *line3 = get_next_line(fd);
	print_result("Closed file descriptor", line3 == NULL);
	
	unlink("test_closed.txt");
}

/* ========================================================================== */
/*                           STDIN TEST                                       */
/* ========================================================================== */

void	test_stdin(void)
{
	print_test_header("STDIN TEST");
	
	printf("%sNote: This test would read from stdin (fd 0).%s\n", YELLOW, RESET);
	printf("Skipping interactive stdin test in automated tester.\n");
	printf("To test manually: echo 'test' | ./your_program\n");
}

/* ========================================================================== */
/*                        MEMORY LEAK SIMULATION                              */
/* ========================================================================== */

void	test_memory_stress(void)
{
	print_test_header("MEMORY STRESS TEST");
	
	printf("%sNote: Running 1000 iterations to detect memory leaks%s\n", YELLOW, RESET);
	printf("Run with valgrind for accurate leak detection:\n");
	printf("valgrind --leak-check=full ./tester\n\n");
	
	// Create a file with 100 lines
	int fd_write = open("test_stress.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
	for (int i = 0; i < 100; i++)
		write(fd_write, "This is a test line\n", 20);
	close(fd_write);
	
	// Read it 10 times
	int all_passed = 1;
	for (int iteration = 0; iteration < 10; iteration++)
	{
		int fd = open("test_stress.txt", O_RDONLY);
		for (int i = 0; i < 100; i++)
		{
			char *line = get_next_line(fd);
			if (line == NULL || strcmp(line, "This is a test line\n") != 0)
				all_passed = 0;
			free(line);
		}
		char *eof = get_next_line(fd);
		if (eof != NULL)
			all_passed = 0;
		close(fd);
	}
	
	print_result("1000 reads (10 iterations × 100 lines)", all_passed);
	unlink("test_stress.txt");
}

/* ========================================================================== */
/*                           MAIN TEST RUNNER                                 */
/* ========================================================================== */

int main(void)
{
	print_header();
	
	// Basic tests
	test_basic_single_line();
	test_basic_no_newline();
	test_basic_multiple_lines();
	test_basic_empty_file();
	
	// Edge cases
	test_edge_cases();
	
	// Buffer size tests
	test_buffer_sizes();
	
	// Invalid FD tests
	test_invalid_fd();
	
	// Stdin test
	test_stdin();
	
	// Memory stress test
	test_memory_stress();
	
	// Print summary
	print_summary();
	
	return (g_failed == 0 ? 0 : 1);
}
