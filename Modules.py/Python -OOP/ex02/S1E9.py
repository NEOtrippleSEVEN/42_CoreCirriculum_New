# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    S1E9.py                                            :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/05/08 18:08:09 by kmurched          #+#    #+#              #
#    Updated: 2026/05/09 22:43:02 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #


from abc import ABC, abstractmethod


class Character(ABC):
    "Docsttring of some sort"

    def __init__(self, first_name: str, is_alive=True):
        self.first_name = first_name
        self.is_alive = is_alive

    @abstractmethod
    def die(self):
        pass


class Stark(Character):
    '''The Stark class is supposed to tell if the person is alive or not'''

    def __init__(self, first_name, is_alive=True):
        '''Stark initialises the same values as Character'''
        super().__init__(first_name, is_alive)

    def die(self):
        '''def die(self) switches bools and confirms person as Dead'''
        self.is_alive = False
