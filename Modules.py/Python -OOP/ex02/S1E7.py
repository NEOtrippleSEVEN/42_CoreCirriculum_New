# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    S1E7.py                                            :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/05/09 23:23:44 by kmurched          #+#    #+#              #
#    Updated: 2026/05/10 20:59:07 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

from S1E9 import Character


class Baratheon(Character):
    """This doc_string is used for family member Baratheon"""

    def __init__(self, first_name, is_alive=True):
        super().__init__(first_name, is_alive)
        self.family_name = "Baratheon"
        self.eyes = "brown"
        self.hairs = "dark"

    def die(self):
        self.is_alive = False

    def __repr__(self):
        """Docstring"""
        return f"Vector: ('{self.family_name}', '{self.eyes}', '{self.hairs}')"

    def __str__(self):
        """Docstring"""
        return f"Vector: ('{self.family_name}', '{self.eyes}, '{self.hairs}')"


class Lannister(Character):
    """This doc_string is used for family member Lannister"""

    def __init__(self, first_name, is_alive=True):
        super().__init__(first_name, is_alive)
        self.family_name = "Lannister"
        self.eyes = "blue"
        self.hairs = "light"

    def die(self):
        self.is_alive = False

    @classmethod
    def create_lannister(cls, first_name, is_alive=True):
        """Docstring"""
        return cls(first_name, is_alive)

    def __repr__(self):
        """Docstring"""
        return f"Vector: ('{self.family_name}', '{self.eyes}', '{self.hairs}')"

    def __str__(self):
        """Docstring"""
        return f"Vector: ('{self.family_name}', '{self.eyes}, '{self.hairs}')"
