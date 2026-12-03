/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   scheduler.c                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 14:50:42 by kmurched          #+#    #+#             */
/*   Updated: 2026/11/23 14:51:36 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "header.h"

/*
** FIFO: arrival order. EDF: earliest deadline, arrival order as tie-breaker.
*/
int	cmp_fifo(t_request a, t_request b)
{
	if (a.arrivale_order < b.arrivale_order)
		return (-1);
	if (a.arrivale_order > b.arrivale_order)
		return (1);
	return (0);
}

int	cmp_edf(t_request a, t_request b)
{
	if (a.deadline < b.deadline)
		return (-1);
	if (a.deadline > b.deadline)
		return (1);
	return (cmp_fifo(a, b));
}

/*
** Remove a coder's request from anywhere in the heap (used on shutdown):
** replace it with the last item, then restore the heap order.
*/
void	queue_remove(t_queue *q, unsigned int coder_id)
{
	int	i;

	i = 0;
	while (i < q->size && q->items[i].coder_id != coder_id)
		i++;
	if (i == q->size)
		return ;
	q->size--;
	if (i == q->size)
		return ;
	q->items[i] = q->items[q->size];
	heap_sift_down(q, i);
	heap_sift_up(q, i);
}
