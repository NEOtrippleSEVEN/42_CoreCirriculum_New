/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   acquire_dongle.c                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 14:03:12 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 14:05:06 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

/*
** We may take the dongle if it is free and cooled down, and either our
** request is at the top of its heap, or the coder at the top could not
** miss its deadline because of us (we would be done, cooldown included,
** before its deadline). So a dongle is never left idle for nothing.
*/
static int	may_take(t_dongle *dongle, t_coders *coder, t_data *data)
{
	t_request		top;
	unsigned long	now;

	now = get_time_ms();
	if (!dongle->available || dongle->wait_queue.size == 0)
		return (0);
	if (dongle->last_release_ms
		&& now - dongle->last_release_ms < data->dongle_cooldown)
		return (0);
	top = queue_peek(&dongle->wait_queue);
	if (top.coder_id == (unsigned int)coder->id)
		return (1);
	return (top.deadline > (long)(now + data->time_to_compile
		+ data->dongle_cooldown + 2));
}

/*
** Called with dongle->mutex locked, when we may not take it yet.
** Cooldown running: sleep until it ends (absolute time, same clock as
** gettimeofday). Otherwise: sleep until a release / broadcast.
*/
static void	wait_turn(t_dongle *dongle, t_coders *coder, t_data *data)
{
	struct timespec	ts;
	unsigned long	target;

	if (!is_running(data) || may_take(dongle, coder, data))
		return ;
	target = dongle->last_release_ms + data->dongle_cooldown;
	if (dongle->available && dongle->last_release_ms
		&& target > get_time_ms())
	{
		ts.tv_sec = target / 1000;
		ts.tv_nsec = (target % 1000) * 1000000;
		pthread_cond_timedwait(&dongle->cond, &dongle->mutex, &ts);
	}
	else
		pthread_cond_wait(&dongle->cond, &dongle->mutex);
}

/*
** Lock both dongles (lower index first). If we may take both, take both
** at once and return NULL. Otherwise take nothing and return the dongle
** we have to wait for.
*/
static t_dongle	*try_take_both(t_coders *coder, t_data *data,
		t_dongle *first, t_dongle *second)
{
	t_dongle	*blocker;

	blocker = NULL;
	pthread_mutex_lock(&first->mutex);
	pthread_mutex_lock(&second->mutex);
	if (!may_take(second, coder, data))
		blocker = second;
	if (!may_take(first, coder, data))
		blocker = first;
	if (!blocker)
	{
		queue_remove(&first->wait_queue, coder->id);
		queue_remove(&second->wait_queue, coder->id);
		first->available = false;
		second->available = false;
	}
	pthread_mutex_unlock(&second->mutex);
	pthread_mutex_unlock(&first->mutex);
	return (blocker);
}

/*
** Returns 1 when the coder holds both dongles, 0 if the simulation stopped.
** A coder never holds one dongle while waiting for the other
** (no hold-and-wait -> no deadlock), and the heaps decide who goes next.
*/
int	acquire_dongles(t_coders *coder, t_data *data)
{
	t_dongle	*first;
	t_dongle	*second;
	t_dongle	*blocker;

	get_dongle_order(coder, &first, &second);
	if (first == second)
		return (lonely_coder(coder, data, first));
	request_dongles(coder, data, first, second);
	while (is_running(data))
	{
		blocker = try_take_both(coder, data, first, second);
		if (!blocker)
		{
			log_action(data, coder->id, "has taken a dongle");
			log_action(data, coder->id, "has taken a dongle");
			return (1);
		}
		pthread_mutex_lock(&blocker->mutex);
		wait_turn(blocker, coder, data);
		pthread_mutex_unlock(&blocker->mutex);
	}
	cancel_requests(coder, first, second);
	return (0);
}
