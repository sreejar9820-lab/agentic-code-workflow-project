
import { useMutation, useQuery } from "@apollo/client";
import { ADD_CAR, GET_CARS } from "@/graphql/queries";
import type { Car } from "@/types";

export interface AddCarInput {
  make: string;
  model: string;
  year: number;
  color: string;
}

interface CarsQueryData {
  cars: Car[];
}

interface AddCarMutationData {
  addCar: Car;
}

export function useCars() {
  const { data, loading, error } = useQuery<CarsQueryData>(GET_CARS);
  const [addCarMutation, { loading: adding, error: addError }] =
    useMutation<AddCarMutationData, AddCarInput>(ADD_CAR, {
      update(cache, result) {
        const addedCar = result.data?.addCar;
        if (!addedCar) {
          return;
        }

        const existing = cache.readQuery<CarsQueryData>({ query: GET_CARS });
        if (!existing) {
          return;
        }

        cache.writeQuery<CarsQueryData>({
          query: GET_CARS,
          data: { cars: [...existing.cars, addedCar] },
        });
      },
    });

  async function addCar(input: AddCarInput) {
    await addCarMutation({ variables: input });
  }

  return {
    cars: data?.cars ?? [],
    loading,
    error,
    addCar,
    adding,
    addError,
  };
}
