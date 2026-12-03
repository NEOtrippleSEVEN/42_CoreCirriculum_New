# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Static_Method.py                                   :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/04/23 19:23:34 by kmurched          #+#    #+#              #
#    Updated: 2026/04/23 19:23:49 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

class Calculator():
    @staticmethod
    def add(a, b):
        "Returns the sum of two numbers"
        return a + b

    @staticmethod
    def subtract(a, b):
        "Returns the difference between two numbers"
        return a - b


""" Calling Static Method on tha class """
print(Calculator.add(5, 7))			# Output 12
print(Calculator.subtract(5, 7))  # Output -2

""" Calling a static method on an instance """
calculator = Calculator()
print(calculator.subtract(5, 7))  # Output: -2

"""
In this example subtract() and add() are both static methods. You can
call them directly on the 'Calculator' class or on an instance of the
class without affecting instance or class state.
"""
