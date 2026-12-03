/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   queue.c                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 14:05:39 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 14:05:41 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

int	init_queue(t_queue *q, int (*cmp)(t_request, t_request), int capacity)
{
	q->items = malloc(sizeof(t_request) * capacity);
	q->size = 0;
	q->capacity = capacity;
	q->cmp = cmp;
	return (q->items != NULL);
}

t_request	queue_peek(t_queue *q)
{
	return (q->items[0]);
}

/* Add at the end of the array, then sift up to its place. */
int	queue_push(t_queue *q, t_request req)
{
	if (q->size >= q->capacity)
		return (0);
	q->items[q->size] = req;
	heap_sift_up(q, q->size);
	q->size++;
	return (1);
}

/* Take the root, move the last item to the root, then sift down. */
t_request	queue_pop(t_queue *q)
{
	t_request	top;

	top = q->items[0];
	q->size--;
	q->items[0] = q->items[q->size];
	heap_sift_down(q, 0);
	return (top);
}

void	destroy_queue(t_queue *q)
{
	free(q->items);
	q->items = NULL;
	q->size = 0;
	q->capacity = 0;
}
