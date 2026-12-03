# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    ft_calculator.py                                   :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/05/10 21:00:23 by kmurched          #+#    #+#              #
#    Updated: 2026/05/10 21:41:52 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

class Calculator:
    def __init__(self, vector):
        self.vector = vector

    def __add__(self, scalar) -> None:
        results = []
        for numbers in self.vector:
            results.append(numbers + scalar)
        self.vector = results
        print(self.vector)

    def __mul__(self, scalar) -> None:
        results = []
        for numbers in self.vector:
            results.append(numbers * scalar)
        self.vector = results
        print(self.vector)

    def __sub__(self, scalar) -> None:
        results = []
        for numbers in self.vector:
            results.append(numbers - scalar)
        self.vector = results
        print(self.vector)

    def __truediv__(self, scalar) -> None:
        results = []
        for numbers in self.vector:
            results.append(numbers / scalar)
        self.vector = results
        print(self.vector)

    def __str__(self):
        return str(self.vector)
