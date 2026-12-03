# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    __doc__explained.py                                :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/03/27 20:10:38 by kmurched          #+#    #+#              #
#    Updated: 2026/03/27 20:21:03 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

def string_reverse(str_1):
    # Returns the reversed string
    # Parameters: The string which is to be reversed
    # Returns: reverse(str_1): the string which gets reversed

    reverse_str1 = ''
    i = len(str_1)
    while i > 0:
        reverse_str1 += str_1[i - 1]
        i = i - 1
    return reverse_str1


print(string_reverse('?deserever eb ot desoppus si gnirts sihT'))
print(string_reverse.__doc__)


def square(a):
    """Returns the square of the given number."""
    return a ** 2  # Corrected exponentiation


# Accessing the docstring
print(square.__doc__)
# Accessing documentation using built-in function help()
help(square)
