#!/bin/bash

# List all directories where your docker-compose.yml files are located
directories=(
    "/home/arya/bsa_uk"
    "/home/arya/bsa_uk/codes/helper_apis/balance_calc"
    "/home/arya/bsa_uk/codes/helper_apis/date_trim_api"
    "/home/arya/bsa_uk/codes/helper_apis/experian_info_extraction"
    "/home/arya/bsa_non_true"
)

for dir in "${directories[@]}"
do
    echo "Processing $dir"

    if [ -f "$dir/docker-compose.yml" ]; then
        cd "$dir" || { echo "Cannot change to directory $dir"; continue; }
        
        echo "Restarting containers in $dir..."
        sudo docker-compose down && sudo docker-compose up -d

        echo "Finished with $dir"
    else
        echo "docker-compose.yml not found in $dir"
    fi

    echo "-----------------------------"
done

echo "All containers have been restarted."
