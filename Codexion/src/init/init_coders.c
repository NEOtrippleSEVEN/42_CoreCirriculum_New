/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   init_coders.c                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 14:20:45 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/23 14:29:35 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

void	init_coders(t_data *data)
{
	unsigned int	i;

	data->coders = malloc(sizeof(t_coders) * data->number_of_coders);
	if (!data->coders)
		error("Coders allocation failed");
	i = 0;
	while (i < data->number_of_coders)
	{
		data->coders[i] = (t_coders){
			.id = i + 1,
			.compiles_done = 0,
			.last_compile_ms = 0,
			.left = &data->dongle[i],
			.right = &data->dongle[(i + 1) % data->number_of_coders],
			.left_idx = i,
			.right_idx = (i + 1) % data->number_of_coders,
			.data = data,
		};
		pthread_mutex_init(&data->coders[i].mutex, NULL);
		i++;
	}
}
