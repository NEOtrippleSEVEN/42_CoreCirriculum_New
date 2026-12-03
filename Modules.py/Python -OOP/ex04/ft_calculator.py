# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    ft_calculator.py                                   :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: kmurched <kmurched@student.42.fr>          +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/05/11 17:33:55 by kmurched          #+#    #+#              #
#    Updated: 2026/05/11 18:14:41 by kmurched         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

class calculator:
    @staticmethod
    def dotproduct(V1, V2) -> None:
        results = 0
        for i in range(len(V1)):
            results += V1[i] * V2[i]
        print(f"Dot product is: {results}")

    @staticmethod
    def add_vec(V1, V2) -> None:
        new_list = []
        for i in range(len(V1)):
            new_list.append(float(V1[i] + V2[i]))
        print(f"Add Vector is : {new_list}")

    @staticmethod
    def sous_vec(V1, V2):
        empty_list = []
        for i in range(len(V1)):
            empty_list.append(float(V1[i] - V2[i]))
        print(f"Sous Vector is : {empty_list}")
