# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    DiamondTrap.py                                     :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/05/10 21:47:56 by kmurched          #+#    #+#              #
#    Updated: 2026/05/11 17:31:41 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

from S1E7 import Baratheon, Lannister

"""Here we are trying to play with Multiple Inheritance one child"""


class King(Baratheon, Lannister):
    def __init__(self, first_name, is_alive=True):
        super().__init__(first_name, is_alive)

    def get_eyes(self):
        return self.eyes

    def get_hairs(self):
        return self.hairs

    def set_eyes(self, color):
        self.eyes = color

    def set_hairs(self, color):
        self.hairs = color


'''
first_name = Joffrey
is_alive = True
family_name = Baratheon
eyes = brown (from Baratheon)
hairs = dark (from Baratheon)
'''
