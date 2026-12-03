/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   pointers_static_var.c                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/28 09:22:45 by kmurched          #+#    #+#             */
/*   Updated: 2026/01/28 10:12:00 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <stdio.h>
#include <stdlib.h>

char	*get_buffer(void)
{
	static char	*buffer = NULL;

	if (buffer == NULL)
	{
		buffer = (char *)malloc(100 * sizeof(char));
		printf("Buffer size set to char[100]\n");
	}
 	return (buffer);
}

void	count_calls(){
	static int counter = 0;
	counter++;
	printf("Called %d times\n", counter);
}

int	main(void)
{
	char	*B1;
	char	*B2;

	B1 = get_buffer(); // Both B1 & B2 are pointing to the same Memory block.
	B2 = get_buffer();
	printf("%d\n", count_calls);
	return (0);
}
