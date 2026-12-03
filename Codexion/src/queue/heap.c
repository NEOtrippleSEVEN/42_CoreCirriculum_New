/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 14:05:39 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/24 14:05:41 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

/*
** Binary min-heap stored in an array:
**   parent of i = (i - 1) / 2, children of i = 2i + 1 and 2i + 2.
** q->cmp decides the order (cmp_fifo or cmp_edf): the "smallest"
** request is always at index 0.
*/
void	heap_swap(t_request *a, t_request *b)
{
	t_request	tmp;

	tmp = *a;
	*a = *b;
	*b = tmp;
}

/* Move item i up while it is smaller than its parent. */
void	heap_sift_up(t_queue *q, int i)
{
	int	parent;

	while (i > 0)
	{
		parent = (i - 1) / 2;
		if (q->cmp(q->items[i], q->items[parent]) >= 0)
			return ;
		heap_swap(&q->items[i], &q->items[parent]);
		i = parent;
	}
}

/* Move item i down while one of its children is smaller. */
void	heap_sift_down(t_queue *q, int i)
{
	int	smallest;
	int	child;

	while (1)
	{
		smallest = i;
		child = 2 * i + 1;
		if (child < q->size && q->cmp(q->items[child], q->items[smallest]) < 0)
			smallest = child;
		child++;
		if (child < q->size && q->cmp(q->items[child], q->items[smallest]) < 0)
			smallest = child;
		if (smallest == i)
			return ;
		heap_swap(&q->items[i], &q->items[smallest]);
		i = smallest;
	}
}
