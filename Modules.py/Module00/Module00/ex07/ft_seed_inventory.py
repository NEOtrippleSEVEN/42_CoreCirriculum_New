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

def ft_seed_inventory(seed_type: str, quantity: int, unit: str) -> None:
    if (unit == "packets"):
        print(f" {seed_type.capitalize()} seeds: {quantity} {unit} available ")
    elif (unit == "grams"):
        print(f" {seed_type.capitalize()} seeds: {quantity} {unit} total ")
    elif (unit == "area"):
        print(f"{seed_type.capitalize()} seeds: covers{quantity}square meters")
    else:
        print("Unknown Unit type")
