/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   static_testing.c                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/01/28 10:12:42 by kmurched          #+#    #+#             */
/*   Updated: 2026/01/29 09:39:35 by kmurched         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include <stdio.h>
#include <stdlib.h>

// int	count_calls(void)
// {
// 	static int	counter = 0;

// 	counter++;
// 	return (counter);
// }

// int	main(void)
// {
// 	printf("Call 1: %d\n", count_calls());
// 	printf("Call 2: %d\n", count_calls());
// 	printf("Call 3: %d\n", count_calls());
// 	return (0);
// }

int	countt_calls(void)
{
	static int	counting = 0;

	counting++;
	printf("Insdie countt_calls: counter = %d\n", counting);
	return counting;
}
int	main(void)
{
	int r1, r2, r3;
	
	printf("First call: \n");
	r1 = countt_calls();
	printf(" Returned: %d\n\n", r1);

	printf("Second call: \n");
	r2 = countt_calls();
	printf(" Returned: %d\n\n", r2);

	printf("Third call: \n");
	r3 = countt_calls();
	printf(" Returned: %d\n\n", r3);

	return (0);
}



/*
LEARNING:
1. Static variable presist between function calls (counter keeps its value)
2. Each call increments the same counter (not a new one each time)
3. FUnction calls need "()" - wihtout them you get the function's address.

*/