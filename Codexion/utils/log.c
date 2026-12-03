/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   log.c                                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 12:45:54 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 13:34:43 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

void	log_action(t_data *data, unsigned int id, char *action)
{
	pthread_mutex_lock(&data->log_mutex);
	if (is_running(data))
		printf("%lu %u %s\n", get_time_ms() - data->start_time, id, action);
	pthread_mutex_unlock(&data->log_mutex);
}
