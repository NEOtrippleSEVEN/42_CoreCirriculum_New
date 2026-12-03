/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   atosch.c                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 12:05:32 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 12:12:16 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

/* The subject requires the value to be exactly "fifo" or "edf". */
t_scheduler	ft_atsch(const char *nptr)
{
	if (ft_strcmp(nptr, "fifo") == 0)
		return (FIFO);
	if (ft_strcmp(nptr, "edf") == 0)
		return (EDF);
	return (error("Scheduler must be exactly \"fifo\" or \"edf\""));
}
