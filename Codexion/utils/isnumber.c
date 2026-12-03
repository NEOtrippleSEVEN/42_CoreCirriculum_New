/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   isnumber.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 12:44:29 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 12:45:33 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

static int	ft_isdigit(int c)
{
	if (c >= '0' && c <= '9')
		return (1);
	return (0);
}

/* Only digits, and the value must fit in an int (no overflow). */
int	ft_isnumber(const char *str)
{
	unsigned long	value;

	if (!str || !*str)
		return (0);
	value = 0;
	while (*str)
	{
		if (!ft_isdigit(*str))
			return (0);
		value = value * 10 + (*str - '0');
		if (value > 2147483647)
			return (0);
		str++;
	}
	return (1);
}
