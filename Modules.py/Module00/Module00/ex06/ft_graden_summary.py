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

def ft_garden_summary() -> None:
    Garden_name = str(input("\nEnter Garden Name: \t"))
    plant_num = int(input("Enter number of Plant: \t"))
    print(f"Garden: \t{Garden_name}")
    print(f"Plants: \t{plant_num}")
    print("Status: \tGrowing Well!")
