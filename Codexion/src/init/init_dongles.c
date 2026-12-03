/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   init_dongles.c                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 14:32:16 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/23 14:38:31 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

/*
** Each wait queue holds at most 2 requests: a dongle is shared by exactly
** two neighbours, and a coder has only one pending request at a time.
*/
void	init_dongles(t_data *data)
{
	unsigned int	i;
	int				(*cmp)(t_request, t_request);

	data->dongle = malloc(sizeof(t_dongle) * data->number_of_coders);
	if (!data->dongle)
		error("Dongles allocation failed");
	if (data->scheduler == FIFO)
		cmp = cmp_fifo;
	else
		cmp = cmp_edf;
	i = 0;
	while (i < data->number_of_coders)
	{
		pthread_mutex_init(&data->dongle[i].mutex, NULL);
		pthread_cond_init(&data->dongle[i].cond, NULL);
		data->dongle[i].available = true;
		data->dongle[i].last_release_ms = 0;
		if (!init_queue(&data->dongle[i].wait_queue, cmp, 2))
			error("Queue allocation failed");
		i++;
	}
}
