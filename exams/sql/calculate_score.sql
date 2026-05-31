CREATE OR REPLACE FUNCTION calculate_exam_score(p_student_exam_id INT)
RETURNS INT AS $$
DECLARE
    total_score INT;
BEGIN
    SELECT COALESCE(SUM(q.points), 0)
    INTO total_score
    FROM exams_studentanswer sa
    JOIN exams_choice c ON sa.selected_choice_id = c.id
    JOIN exams_question q ON sa.question_id = q.id
    WHERE sa.student_exam_id = p_student_exam_id
      AND c.is_correct = TRUE;

    UPDATE exams_studentexam
    SET score = total_score
    WHERE id = p_student_exam_id;

    RETURN total_score;
END;
$$ LANGUAGE plpgsql;
