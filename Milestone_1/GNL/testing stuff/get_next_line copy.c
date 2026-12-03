/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   get_next_line.c                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/28 07:58:40 by kmurched          #+#    #+#             */
/*   Updated: 2026/01/29 18:58:40 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "get_next_line.h"

static char	*append_buf(char *stash, char *buf)
{
	char	*tmp;

	tmp = ft_strjoin(stash, buf);
	free(stash);
	return (tmp);
}

static char	*read_and_append(int fd, char *stash)
{
	char	buf[BUFFER_SIZE + 1];
	char	*tmp;
	ssize_t	r;

	if (!stash)
	{
		stash = malloc(1);
		if (!stash)
			return (NULL);
		stash[0] = '\0';
	}
	r = 1;
	while (r > 0 && !ft_strchr(stash, '\n'))
	{
		r = read(fd, buf, BUFFER_SIZE);
		if (r < 0)
			return (free(stash), NULL);
		buf[r] = '\0';
		tmp = ft_strjoin(stash, buf);
		free(stash);
		stash = tmp;
	}
	return (stash);
}

static char	*extract_line(char *leftover_data)
{
	char	*line;
	size_t	i;

	i = 0;
	if (!leftover_data || !leftover_data[i])
		return (NULL);
	while (leftover_data[i] && leftover_data[i] != '\n')
		i++;
	if (leftover_data[i] == '\n')
		i++;
	line = ft_substr(leftover_data, 0, i);
	return (line);
}

static char	*update_leftover(char *leftover_data)
{
	char	*new_leftover;
	size_t	i;

	i = 0;
	while (leftover_data[i] && leftover_data[i] != '\n')
		i++;
	if (!leftover_data[i])
	{
		free(leftover_data);
		return (NULL);
	}
	new_leftover = ft_substr(leftover_data, i + 1, ft_strlen(leftover_data) - (i
				+ 1));
	free(leftover_data);
	return (new_leftover);
}

char	*get_next_line(int fd)
{
	static char	*leftover_data;
	char		*line;

	if (fd < 0 || BUFFER_SIZE <= 0)
		return (NULL);
	leftover_data = read_and_append(fd, leftover_data);
	if (!leftover_data)
		return (NULL);
	line = extract_line(leftover_data);
	leftover_data = update_leftover(leftover_data);
	return (line);
}
