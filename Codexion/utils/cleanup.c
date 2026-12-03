/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   cleanup.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 12:18:34 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 12:41:44 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

static void	cleanup_dongles(t_data *data)
{
	unsigned int	i;

	if (!data->dongle)
		return ;
	i = 0;
	while (i < data->number_of_coders)
	{
		pthread_mutex_destroy(&data->dongle[i].mutex);
		pthread_cond_destroy(&data->dongle[i].cond);
		destroy_queue(&data->dongle[i].wait_queue);
		i++;
	}
	free(data->dongle);
	data->dongle = NULL;
}

static void	cleanup_mutexes(t_data *data)
{
	unsigned int	i;

	i = 0;
	while (i < data->number_of_coders)
		pthread_mutex_destroy(&data->coders[i++].mutex);
	pthread_mutex_destroy(&data->log_mutex);
	pthread_mutex_destroy(&data->sim_mutex);
	pthread_mutex_destroy(&data->counter_mutex);
}

void	cleanup(t_data *data)
{
	if (!data)
		return ;
	cleanup_dongles(data);
	cleanup_mutexes(data);
	if (data->coders)
	{
		free(data->coders);
		data->coders = NULL;
	}
}
