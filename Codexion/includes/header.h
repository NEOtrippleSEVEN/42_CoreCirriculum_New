/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   header.h                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 14:00:00 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 14:00:00 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef HEADER_H
# define HEADER_H

# include <pthread.h>
# include <stdio.h>
# include <stdlib.h>
# include <sys/time.h>
# include <unistd.h>
# include "struct.h"

/* Parsing */
void			parsing(int argc, char *argv[], t_data *data);

/* Init */
void			init_data(t_data *data);
void			init_coders(t_data *data);
void			init_dongles(t_data *data);

/* Priority queue & scheduling */
int				init_queue(t_queue *q, int (*cmp)(t_request, t_request),
					int capacity);
int				queue_push(t_queue *q, t_request req);
void			destroy_queue(t_queue *q);
t_request		queue_peek(t_queue *q);
t_request		queue_pop(t_queue *q);
int				cmp_fifo(t_request a, t_request b);
int				cmp_edf(t_request a, t_request b);
void			queue_remove(t_queue *q, unsigned int coder_id);
void			heap_swap(t_request *a, t_request *b);
void			heap_sift_up(t_queue *q, int i);
void			heap_sift_down(t_queue *q, int i);

/* Threads */
void			*coder_routine(void *arg);
void			*monitor_routine(void *arg);

/* Dongles */
int				acquire_dongles(t_coders *coder, t_data *data);
void			release_dongle(t_dongle *dongle);
void			release_dongles(t_coders *coder);
void			get_dongle_order(t_coders *coder, t_dongle **first,
					t_dongle **second);
void			request_dongles(t_coders *coder, t_data *data,
					t_dongle *first, t_dongle *second);
void			cancel_requests(t_coders *coder, t_dongle *first,
					t_dongle *second);
int				lonely_coder(t_coders *coder, t_data *data, t_dongle *d);

/* Simulation */
void			wake_all(t_data *data);
int				is_running(t_data *data);

/* Utils */
t_scheduler		ft_atsch(const char *nptr);
unsigned int	ft_atoui(const char *nptr);
void			cleanup(t_data *data);
int				error(const char *msg);
int				ft_isnumber(const char *str);
void			log_action(t_data *data, unsigned int id, char *action);
int				ft_strcmp(const char *s1, const char *s2);
size_t			ft_strlen(const char *s);
void			ft_usleep(unsigned long ms, t_data *data);
unsigned long	get_time_ms(void);

#endif
