NAME		= codexion
CC			= cc
CFLAGS		= -Wall -Wextra -Werror -pthread
INCLUDES	= -Iincludes
HEADERS		= includes/header.h includes/struct.h

SRCS		= main.c \
			  src/parsing/parsing.c \
			  src/init/init_data.c \
			  src/init/init_coders.c \
			  src/init/init_dongles.c \
			  src/queue/queue.c \
			  src/queue/heap.c \
			  src/queue/scheduler.c \
			  src/dongles/acquire_dongle.c \
			  src/dongles/release_dongles.c \
			  src/dongles/dongles_order.c \
			  src/threads/coder_routine.c \
			  src/threads/monitor.c \
			  utils/atosch.c \
			  utils/atoui.c \
			  utils/cleanup.c \
			  utils/error.c \
			  utils/isnumber.c \
			  utils/log.c \
			  utils/strcmp.c \
			  utils/strlen.c \
			  utils/time.c

OBJS		= $(SRCS:.c=.o)

all: $(NAME)

$(NAME): $(OBJS)
	$(CC) $(CFLAGS) $(OBJS) -o $(NAME)

%.o: %.c $(HEADERS)
	$(CC) $(CFLAGS) $(INCLUDES) -c $< -o $@

clean:
	rm -f $(OBJS)

fclean: clean
	rm -f $(NAME)

re: fclean all

.PHONY: all clean fclean re
