

# ########################################################################### #
# #                                                                           #
# #                                                       :::      ::::::::   #
# #   script.py                                          :+:      :+:    :+:  #
# #                                                   +:+ +:+         +:+     #
# #   By: your-login <your-login@student.42.fr>      +#+  +:+       +#+       #
# #                                               +#+#+#+#+#+   +#+           #
# #   Created: 2026/01/27 10:00:00 by your-login       #+#    #+#             #
# #   Updated: 2026/01/27 12:00:00 by your-login      ###   ########.fr       #
# #                                                                           #
# ########################################################################### #

def ft_count_harvest_iterative():
    x = range(1, 6)
    for n in x:
        print(n)
    print("Harvest time!\n")


def ft_count_harvest_recursive(current=1, total=None):
    if (total is None):
        total = int(input("Days Until Harvest: "))
    print(f"Day {current}")
    if (current < total):
        ft_count_harvest_recursive(current + 1, total)
    else:
        print("Harvest Time!")
