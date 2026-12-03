# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    range_explained.py                                 :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/03/27 20:29:54 by kmurched          #+#    #+#              #
#    Updated: 2026/03/27 20:41:46 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

""" Range is a Python object that represents an interval of ints.
Usually the numbers are consequtive, but you can also specify.
"""

# Examples
list(range(5))
print(f"{list}")
[0, 1, 2, 3, 4]

list(range(1, 7))
print(f"{list}")
[1, 2, 3, 4, 5, 6]

list(range(1, 20, 2))
print(f"{list}")
[1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
