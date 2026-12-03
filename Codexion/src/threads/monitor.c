/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   monitor.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 11:31:59 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 12:02:28 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

static void	handle_burnout(t_data *data, unsigned int idx, unsigned long now)
{
	pthread_mutex_lock(&data->log_mutex);
	printf("%lu %d burned out\n", now - data->start_time, data->coders[idx].id);
	pthread_mutex_lock(&data->sim_mutex);
	data->running = false;
	pthread_mutex_unlock(&data->sim_mutex);
	pthread_mutex_unlock(&data->log_mutex);
	wake_all(data);
}

static void	check_burnout(t_data *data)
{
	unsigned int	i;
	unsigned long	now;
	unsigned long	last;
	int				done;

	i = 0;
	while (i < data->number_of_coders)
	{
		pthread_mutex_lock(&data->coders[i].mutex);
		done = (data->coders[i].compiles_done
				>= data->number_of_compiles_required);
		last = data->coders[i].last_compile_ms;
		pthread_mutex_unlock(&data->coders[i].mutex);
		now = get_time_ms();
		if (!done && now - last >= data->time_to_burnout)
		{
			handle_burnout(data, i, now);
			return ;
		}
		i++;
	}
}

static void	check_all_done(t_data *data)
{
	unsigned int	i;
	int				done;

	i = 0;
	while (i < data->number_of_coders)
	{
		pthread_mutex_lock(&data->coders[i].mutex);
		done = (data->coders[i].compiles_done
				>= data->number_of_compiles_required);
		pthread_mutex_unlock(&data->coders[i].mutex);
		if (!done)
			return ;
		i++;
	}
	pthread_mutex_lock(&data->sim_mutex);
	data->running = false;
	pthread_mutex_unlock(&data->sim_mutex);
	wake_all(data);
}

void	*monitor_routine(void *arg)
{
	t_data	*data;

	data = (t_data *)arg;
	while (is_running(data))
	{
		check_burnout(data);
		if (!is_running(data))
			break ;
		check_all_done(data);
		usleep(1000);
	}
	return (NULL);
}
