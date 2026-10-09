User 
Problem
Completion
Tip

User : {
    user_id Primary Key autoincrement
    discord_id UNIQUE
    leetcode_name NULL
}

Problem {
    Problem_id Primary
    problem_name
    difficulty
    link
    slug UNIQUE
}

tips {
    tips_id
    problem_id (foreign, perhaps?)
    depth
    text
}

Completion {
    user_id problem_id COMPOSITE
    completed_at
}