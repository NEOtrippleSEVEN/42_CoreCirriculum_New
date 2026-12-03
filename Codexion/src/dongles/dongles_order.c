/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   dongles_order.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 14:08:02 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/23 14:12:44 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

/*
** first = the dongle with the LOWER index. Both mutexes are always locked
** in this global order, so two coders can never wait on each other's
** mutex (no deadlock on the locks themselves).
*/
void	get_dongle_order(t_coders *coder, t_dongle **first, t_dongle **second)
{
	if (coder->left_idx <= coder->right_idx)
	{
		*first = coder->left;
		*second = coder->right;
	}
	else
	{
		*first = coder->right;
		*second = coder->left;
	}
}

/*
** Register ONE request (same deadline, same arrival number) in the queues
** of both dongles. Both heaps use the same key, so the most urgent coder
** is at the top of both of its queues.
*/
void	request_dongles(t_coders *coder, t_data *data, t_dongle *first,
		t_dongle *second)
{
	t_request	req;

	req.coder_id = coder->id;
	req.deadline = coder->last_compile_ms + data->time_to_burnout;
	pthread_mutex_lock(&data->counter_mutex);
	req.arrivale_order = data->request_counter++;
	pthread_mutex_unlock(&data->counter_mutex);
	pthread_mutex_lock(&first->mutex);
	queue_push(&first->wait_queue, req);
	pthread_mutex_unlock(&first->mutex);
	pthread_mutex_lock(&second->mutex);
	queue_push(&second->wait_queue, req);
	pthread_mutex_unlock(&second->mutex);
}

/* Simulation stopped while waiting: withdraw our request from both. */
void	cancel_requests(t_coders *coder, t_dongle *first, t_dongle *second)
{
	pthread_mutex_lock(&first->mutex);
	queue_remove(&first->wait_queue, coder->id);
	pthread_mutex_unlock(&first->mutex);
	pthread_mutex_lock(&second->mutex);
	queue_remove(&second->wait_queue, coder->id);
	pthread_mutex_unlock(&second->mutex);
}

/*
** One coder = one dongle on the table: take it, then wait for the monitor
** to report the burnout (compiling is impossible).
*/
int	lonely_coder(t_coders *coder, t_data *data, t_dongle *d)
{
	pthread_mutex_lock(&d->mutex);
	d->available = false;
	pthread_mutex_unlock(&d->mutex);
	log_action(data, coder->id, "has taken a dongle");
	while (is_running(data))
		usleep(500);
	release_dongle(d);
	return (0);
}
