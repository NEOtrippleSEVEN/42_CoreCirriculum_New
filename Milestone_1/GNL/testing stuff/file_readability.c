/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   file_readability.c                                 :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/29 07:47:55 by kmurched          #+#    #+#             */
/*   Updated: 2026/01/29 13:52:11 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int	main(int argc, char *argc[])
{
	int		fd;
	char	buffer[1000];
	ssize_t bytes_read;
	int		total_bytes = 0;

	if(argc != 2)
	{
		printf("Usage: %s <filename>\n", argv[0]);
		exit(EXIT_FAILURE);
	}

}
