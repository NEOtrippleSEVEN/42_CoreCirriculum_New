/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   init_data.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 14:29:49 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/23 14:31:43 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

void	init_data(t_data *data)
{
	init_dongles(data);
	init_coders(data);
	pthread_mutex_init(&data->log_mutex, NULL);
	pthread_mutex_init(&data->sim_mutex, NULL);
	pthread_mutex_init(&data->counter_mutex, NULL);
	data->request_counter = 0;
	data->running = false;
}
