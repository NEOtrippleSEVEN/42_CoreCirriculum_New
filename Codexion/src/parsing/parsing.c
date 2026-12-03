/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   parsing.c                                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 14:40:59 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/23 14:49:52 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

void	parsing(int argc, char *argv[], t_data *data)
{
	int	i;

	if (argc != 9)
		error("Expected 8 arguments");
	i = 1;
	while (i < 8)
	{
		if (!ft_isnumber(argv[i++]))
			error("First 7 arguments must be positive integers");
	}
	*data = (t_data){
		.number_of_coders = ft_atoui(argv[1]),
		.time_to_burnout = ft_atoui(argv[2]),
		.time_to_compile = ft_atoui(argv[3]),
		.time_to_debug = ft_atoui(argv[4]),
		.time_to_refactor = ft_atoui(argv[5]),
		.number_of_compiles_required = ft_atoui(argv[6]),
		.dongle_cooldown = ft_atoui(argv[7]),
		.scheduler = ft_atsch(argv[8]),
	};
	if (!data->number_of_coders || !data->time_to_burnout
		|| !data->time_to_compile || !data->time_to_debug
		|| !data->time_to_refactor)
		error("coders, burnout, compile, debug and refactor must be > 0");
}
