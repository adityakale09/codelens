export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface Repository {
  id: string;
  name: string;
  description: string | null;
  source_type: string;
  source_url: string | null;
  status: string;
  status_message: string | null;
  created_at: string;
}

export interface Lesson {
  id: string;
  title: string;
  description: string | null;
  difficulty: string;
  estimated_minutes: number;
  order_index: number;
  status?: string;
}

export interface LessonDetail extends Lesson {
  content: string;
  code_examples: CodeExample[];
  checkpoints: Checkpoint[];
}

export interface CodeExample {
  language: string;
  code: string;
  explanation: string;
}

export interface Checkpoint {
  question: string;
  answer: string;
  explanation: string;
}

export interface Quiz {
  id: string;
  title: string;
  questions: Question[];
}

export interface Question {
  question_id: string;
  type: string;
  question: string;
  options: string[];
  correct_answer: string;
  explanation: string;
}

export interface Challenge {
  id: string;
  title: string;
  description: string;
  language: string;
  starter_code: string;
  test_cases: TestCase[];
  hints: string[];
}

export interface TestCase {
  name: string;
  input: string;
  expected_output: string;
  is_hidden: boolean;
}

export interface Progress {
  id: string;
  lesson_id: string | null;
  challenge_id: string | null;
  status: string;
  quiz_score: number | null;
  challenge_score: number | null;
}

export interface Roadmap {
  repo_id: string;
  repo_name: string;
  primary_language: string;
  estimated_total_hours: number;
  modules: Module[];
}

export interface Module {
  module_id: string;
  title: string;
  description: string;
  difficulty: string;
  estimated_minutes: number;
}
