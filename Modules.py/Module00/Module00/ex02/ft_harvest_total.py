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

def ft_harvest_total():
    day_1 = int(input("\nDay 1 harvest: \t"))
    day_2 = int(input("Day 2 harvest: \t"))
    day_3 = int(input("Day 3 harvest: \t"))
    total_harvest = day_1 + day_2 + day_3
    print(f"Total harvest: \t{total_harvest}\n")
