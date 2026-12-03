# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Tester.py                                          :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/05/10 21:48:08 by kmurched          #+#    #+#              #
#    Updated: 2026/05/11 17:32:01 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

from DiamondTrap import King

Joffrey = King("Joffrey")
print(Joffrey.__dict__)
Joffrey.set_eyes("blue")
Joffrey.set_hairs("light")
print(Joffrey.get_eyes())
print(Joffrey.get_hairs())
print(Joffrey.__dict__)
