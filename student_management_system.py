#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生管理系统 - Student Management System
基于 Python 控制台实现
支持学生信息的增删改查、成绩计算、数据持久化
"""

import json
import os
import re
from typing import List, Dict, Optional, Any


class Student:
    """学生类，包含学生基本信息和成绩"""

    def __init__(self, student_id: str, name: str, gender: str, age: int,
                 class_name: str, phone: str, scores: Dict[str, float]):
        """
        初始化学生对象

        Args:
            student_id: 学号
            name: 姓名
            gender: 性别 (男/女)
            age: 年龄
            class_name: 班级名称
            phone: 电话号码
            scores: 三科成绩字典，例如 {"语文": 85.5, "数学": 92.0, "英语": 78.5}
        """
        self.student_id = student_id
        self.name = name
        self.gender = gender
        self.age = age
        self.class_name = class_name
        self.phone = phone
        self.scores = scores

    @property
    def total_score(self) -> float:
        """计算总分"""
        return sum(self.scores.values())

    @property
    def average_score(self) -> float:
        """计算平均分"""
        return self.total_score / len(self.scores) if self.scores else 0.0

    def to_dict(self) -> Dict[str, Any]:
        """将学生对象转换为字典"""
        return {
            "student_id": self.student_id,
            "name": self.name,
            "gender": self.gender,
            "age": self.age,
            "class_name": self.class_name,
            "phone": self.phone,
            "scores": self.scores,
            "total_score": self.total_score,
            "average_score": round(self.average_score, 2)
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Student':
        """从字典创建学生对象"""
        # 不包含 total_score 和 average_score，它们会自动计算
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            gender=data["gender"],
            age=data["age"],
            class_name=data["class_name"],
            phone=data["phone"],
            scores=data["scores"]
        )

    def __str__(self) -> str:
        """返回学生信息的字符串表示"""
        return (f"学号: {self.student_id}, 姓名: {self.name}, 性别: {self.gender}, "
                f"年龄: {self.age}, 班级: {self.class_name}, 电话: {self.phone}, "
                f"成绩: {self.scores}, 总分: {self.total_score}, 平均分: {self.average_score:.2f}")


class InputValidator:
    """输入校验类"""

    @staticmethod
    def validate_student_id(student_id: str) -> bool:
        """校验学号：数字+字母的组合，长度3-10位"""
        return bool(re.match(r'^[A-Za-z0-9]{3,10}$', student_id))

    @staticmethod
    def validate_name(name: str) -> bool:
        """校验姓名：中英文，长度2-20位"""
        return bool(re.match(r'^[一-龥A-Za-z]{2,20}$', name))

    @staticmethod
    def validate_gender(gender: str) -> bool:
        """校验性别：'男'或'女'"""
        return gender in ['男', '女']

    @staticmethod
    def validate_age(age: str) -> bool:
        """校验年龄：5-60岁"""
        try:
            age_num = int(age)
            return 5 <= age_num <= 60
        except ValueError:
            return False

    @staticmethod
    def validate_class_name(class_name: str) -> bool:
        """校验班级名称：字母数字和中文，长度1-20位"""
        return bool(re.match(r'^[一-龥A-Za-z0-9]{1,20}$', class_name))

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """校验电话号码：11位数字"""
        return bool(re.match(r'^1[3-9]\d{9}$', phone))

    @staticmethod
    def validate_score(score_str: str) -> bool:
        """校验成绩：0-100的数值，支持小数"""
        try:
            score = float(score_str)
            return 0 <= score <= 100
        except ValueError:
            return False


class StudentManager:
    """学生管理类，负责所有学生数据的操作"""

    DATA_FILE = "students_data.json"

    def __init__(self):
        self.students: List[Student] = []
        self.validator = InputValidator()
        self.load_data()

    def add_student(self, student: Student) -> bool:
        """添加学生，检查学号是否重复"""
        for s in self.students:
            if s.student_id == student.student_id:
                return False  # 学号重复
        self.students.append(student)
        self.save_data()
        return True

    def get_all_students(self) -> List[Student]:
        """获取所有学生"""
        return self.students

    def get_student_by_id(self, student_id: str) -> Optional[Student]:
        """根据学号查询学生"""
        for student in self.students:
            if student.student_id == student_id:
                return student
        return None

    def get_student_by_name(self, name: str) -> List[Student]:
        """根据姓名查询学生（可能有多人同名）"""
        return [student for student in self.students if student.name == name]

    def update_student(self, student_id: str, updated_data: Dict[str, Any]) -> bool:
        """更新学生信息"""
        student = self.get_student_by_id(student_id)
        if not student:
            return False

        # 更新字段
        if "name" in updated_data:
            student.name = updated_data["name"]
        if "gender" in updated_data:
            student.gender = updated_data["gender"]
        if "age" in updated_data:
            student.age = updated_data["age"]
        if "class_name" in updated_data:
            student.class_name = updated_data["class_name"]
        if "phone" in updated_data:
            student.phone = updated_data["phone"]
        if "scores" in updated_data:
            student.scores = updated_data["scores"]

        self.save_data()
        return True

    def delete_student(self, student_id: str) -> bool:
        """删除学生"""
        student = self.get_student_by_id(student_id)
        if not student:
            return False

        self.students.remove(student)
        self.save_data()
        return True

    def calculate_ranking(self) -> List[Dict[str, Any]]:
        """计算成绩排名"""
        ranked_students = []
        for student in self.students:
            ranked_students.append({
                "student": student,
                "total_score": student.total_score,
                "average_score": student.average_score
            })

        # 按总分从高到低排序
        ranked_students.sort(key=lambda x: x["total_score"], reverse=True)

        # 添加排名
        result = []
        for i, item in enumerate(ranked_students, 1):
            result.append({
                "rank": i,
                "student": item["student"],
                "total_score": item["total_score"],
                "average_score": item["average_score"]
            })

        return result

    def save_data(self):
        """保存数据到文件"""
        try:
            data = [student.to_dict() for student in self.students]
            with open(self.DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存数据失败: {e}")

    def load_data(self):
        """从文件加载数据"""
        try:
            if os.path.exists(self.DATA_FILE):
                with open(self.DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.students = [Student.from_dict(item) for item in data]
                print(f"成功加载 {len(self.students)} 条学生记录")
            else:
                print("未找到数据文件，创建新数据库")
                self.students = []
        except Exception as e:
            print(f"加载数据失败: {e}")
            self.students = []

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        if not self.students:
            return {}

        total_students = len(self.students)
        total_scores = [s.total_score for s in self.students]
        avg_scores = [s.average_score for s in self.students]

        return {
            "total_students": total_students,
            "max_total_score": max(total_scores) if total_scores else 0,
            "min_total_score": min(total_scores) if total_scores else 0,
            "avg_total_score": sum(total_scores) / len(total_scores) if total_scores else 0,
            "max_average_score": max(avg_scores) if avg_scores else 0,
            "min_average_score": min(avg_scores) if avg_scores else 0,
            "avg_average_score": sum(avg_scores) / len(avg_scores) if avg_scores else 0
        }


class StudentManagementSystem:
    """学生管理系统主类，负责用户交互"""

    def __init__(self):
        self.manager = StudentManager()
        self.validator = InputValidator()
        self.running = True

    def display_menu(self):
        """显示主菜单"""
        print("\n" + "=" * 50)
        print("学生管理系统")
        print("=" * 50)
        print("1. 添加学生信息")
        print("2. 查看所有学生")
        print("3. 按学号查询")
        print("4. 按姓名查询")
        print("5. 修改学生信息")
        print("6. 删除学生信息")
        print("7. 成绩排名")
        print("8. 系统统计")
        print("9. 退出系统")
        print("=" * 50)

    def get_input_with_validation(self, prompt: str, validation_func, error_msg: str, allow_empty: bool = False):
        """获取输入并进行验证"""
        while True:
            value = input(prompt).strip()
            if allow_empty and value == "":
                return None
            if validation_func(value):
                return value
            print(f"输入无效！{error_msg}")

    def get_numeric_input(self, prompt: str, min_val: float = None, max_val: float = None) -> float:
        """获取数值输入"""
        while True:
            try:
                value = float(input(prompt).strip())
                if min_val is not None and value < min_val:
                    print(f"输入值不能小于 {min_val}")
                    continue
                if max_val is not None and value > max_val:
                    print(f"输入值不能大于 {max_val}")
                    continue
                return value
            except ValueError:
                print("请输入有效的数字！")

    def add_student_interactive(self):
        """交互式添加学生"""
        print("\n--- 添加学生信息 ---")

        # 学号
        student_id = self.get_input_with_validation(
            "请输入学号 (3-10位字母数字): ",
            self.validator.validate_student_id,
            "学号必须是3-10位字母数字组合"
        )

        # 检查学号是否重复
        if self.manager.get_student_by_id(student_id):
            print("错误！该学号已存在，请使用其他学号")
            return

        # 姓名
        name = self.get_input_with_validation(
            "请输入姓名 (2-20位中英文): ",
            self.validator.validate_name,
            "姓名必须是2-20位中英文"
        )

        # 性别
        gender = self.get_input_with_validation(
            "请输入性别 (男/女): ",
            self.validator.validate_gender,
            "性别必须是'男'或'女'"
        )

        # 年龄
        age_str = self.get_input_with_validation(
            "请输入年龄 (5-60岁): ",
            self.validator.validate_age,
            "年龄必须是5-60之间的整数"
        )
        age = int(age_str)

        # 班级
        class_name = self.get_input_with_validation(
            "请输入班级 (1-20位中英文字母数字): ",
            self.validator.validate_class_name,
            "班级名称必须是1-20位中英文字母数字"
        )

        # 电话
        phone = self.get_input_with_validation(
            "请输入电话号码 (11位数字): ",
            self.validator.validate_phone,
            "电话号码必须是11位数字"
        )

        # 三科成绩
        print("\n请输入三科成绩 (0-100分): ")
        scores = {}
        subjects = ["语文", "数学", "英语"]

        for subject in subjects:
            score_str = self.get_input_with_validation(
                f"请输入{subject}成绩: ",
                self.validator.validate_score,
                "成绩必须是0-100之间的数字"
            )
            scores[subject] = float(score_str)

        # 创建学生对象并添加
        student = Student(student_id, name, gender, age, class_name, phone, scores)

        if self.manager.add_student(student):
            print(f"学生 {name} (学号: {student_id}) 添加成功！")
        else:
            print("添加失败！学号重复")

    def view_all_students(self):
        """查看所有学生"""
        print("\n--- 所有学生信息 ---")
        students = self.manager.get_all_students()

        if not students:
            print("当前没有学生信息")
            return

        print(f"共有 {len(students)} 名学生:")
        print("-" * 100)
        print(f"{'序号':<4} {'学号':<10} {'姓名':<8} {'性别':<4} {'年龄':<4} {'班级':<10} {'电话':<13} {'语文':<6} {'数学':<6} {'英语':<6} {'总分':<8} {'平均分':<6}")
        print("-" * 100)

        for i, student in enumerate(students, 1):
            scores = student.scores
            print(f"{i:<4} {student.student_id:<10} {student.name:<8} {student.gender:<4} "
                  f"{student.age:<4} {student.class_name:<10} {student.phone:<13} "
                  f"{scores.get('语文', 0):<6} {scores.get('数学', 0):<6} {scores.get('英语', 0):<6} "
                  f"{student.total_score:<8} {student.average_score:<6.2f}")

    def search_by_id(self):
        """按学号查询"""
        print("\n--- 按学号查询 ---")
        student_id = input("请输入要查询的学号: ").strip()

        student = self.manager.get_student_by_id(student_id)
        if student:
            self.display_student_detail(student)
        else:
            print(f"未找到学号为 {student_id} 的学生")

    def search_by_name(self):
        """按姓名查询"""
        print("\n--- 按姓名查询 ---")
        name = input("请输入要查询的姓名: ").strip()

        students = self.manager.get_student_by_name(name)
        if students:
            print(f"找到 {len(students)} 位姓名相同的同学:")
            for i, student in enumerate(students, 1):
                print(f"\n第 {i} 位同学:")
                self.display_student_detail(student)
        else:
            print(f"未找到姓名为 {name} 的学生")

    def modify_student(self):
        """修改学生信息"""
        print("\n--- 修改学生信息 ---")
        student_id = input("请输入要修改的学生学号: ").strip()

        student = self.manager.get_student_by_id(student_id)
        if not student:
            print(f"未找到学号为 {student_id} 的学生")
            return

        print("\n当前学生信息:")
        self.display_student_detail(student)
        print("\n请选择要修改的项目 (不修改直接回车):")

        updated_data = {}

        # 修改姓名
        new_name = input(f"姓名 (当前: {student.name}, 不修改直接回车): ").strip()
        if new_name and self.validator.validate_name(new_name):
            updated_data["name"] = new_name
        elif new_name:
            print("姓名格式无效，保持不变")

        # 修改性别
        new_gender = input(f"性别 (当前: {student.gender}, 男/女, 不修改直接回车): ").strip()
        if new_gender and self.validator.validate_gender(new_gender):
            updated_data["gender"] = new_gender
        elif new_gender:
            print("性别格式无效，保持不变")

        # 修改年龄
        new_age = input(f"年龄 (当前: {student.age}, 不修改直接回车): ").strip()
        if new_age and self.validator.validate_age(new_age):
            updated_data["age"] = int(new_age)
        elif new_age:
            print("年龄格式无效，保持不变")

        # 修改班级
        new_class = input(f"班级 (当前: {student.class_name}, 不修改直接回车): ").strip()
        if new_class and self.validator.validate_class_name(new_class):
            updated_data["class_name"] = new_class
        elif new_class:
            print("班级格式无效，保持不变")

        # 修改电话
        new_phone = input(f"电话 (当前: {student.phone}, 不修改直接回车): ").strip()
        if new_phone and self.validator.validate_phone(new_phone):
            updated_data["phone"] = new_phone
        elif new_phone:
            print("电话格式无效，保持不变")

        # 修改成绩
        print("\n修改成绩 (不修改直接回车): ")
        subjects = ["语文", "数学", "英语"]
        new_scores = student.scores.copy()
        modified_score = False

        for subject in subjects:
            current_score = student.scores.get(subject, 0)
            score_input = input(f"{subject} (当前: {current_score}): ").strip()
            if score_input:
                if self.validator.validate_score(score_input):
                    new_scores[subject] = float(score_input)
                    modified_score = True
                else:
                    print(f"{subject}成绩格式无效，保持不变")

        if modified_score:
            updated_data["scores"] = new_scores

        if updated_data:
            if self.manager.update_student(student_id, updated_data):
                print("学生信息修改成功！")
                print("修改后的信息:")
                updated_student = self.manager.get_student_by_id(student_id)
                self.display_student_detail(updated_student)
            else:
                print("修改失败！")
        else:
            print("没有需要修改的内容")

    def delete_student_interactive(self):
        """删除学生信息（带确认）"""
        print("\n--- 删除学生信息 ---")
        student_id = input("请输入要删除的学生学号: ").strip()

        student = self.manager.get_student_by_id(student_id)
        if not student:
            print(f"未找到学号为 {student_id} 的学生")
            return

        print("\n要删除的学生信息:")
        self.display_student_detail(student)
        print("\n[警告]  警告：此操作不可撤销！")

        confirm = input("确认删除？(输入 'yes' 或 'y' 确认): ").strip().lower()
        if confirm in ['yes', 'y']:
            if self.manager.delete_student(student_id):
                print(f"学生 {student.name} (学号: {student_id}) 已成功删除")
            else:
                print("删除失败！")
        else:
            print("删除操作已取消")

    def display_ranking(self):
        """显示成绩排名"""
        print("\n--- 成绩排名 ---")

        ranking = self.manager.calculate_ranking()
        if not ranking:
            print("当前没有学生信息")
            return

        print("排名按照总分从高到低:")
        print("-" * 100)
        print(f"{'名次':<6} {'学号':<10} {'姓名':<8} {'班级':<10} {'语文':<6} {'数学':<6} {'英语':<6} {'总分':<8} {'平均分':<8}")
        print("-" * 100)

        for item in ranking:
            student = item["student"]
            scores = student.scores
            print(f"{item['rank']:<6} {student.student_id:<10} {student.name:<8} "
                  f"{student.class_name:<10} {scores.get('语文', 0):<6} "
                  f"{scores.get('数学', 0):<6} {scores.get('英语', 0):<6} "
                  f"{item['total_score']:<8} {item['average_score']:<8.2f}")

        print("-" * 100)

        # 显示前三名
        if len(ranking) >= 3:
            print("\n[Top] 前三名:")
            for i in range(min(3, len(ranking))):
                item = ranking[i]
                print(f"第{i+1}名: {item['student'].name} (总分: {item['total_score']}, 平均分: {item['average_score']:.2f})")

    def display_statistics(self):
        """显示系统统计信息"""
        print("\n--- 系统统计 ---")

        stats = self.manager.get_statistics()
        if not stats:
            print("当前没有学生信息")
            return

        print(f"学生总数: {stats['total_students']}")
        print(f"最高总分: {stats['max_total_score']:.2f}")
        print(f"最低总分: {stats['min_total_score']:.2f}")
        print(f"平均总分: {stats['avg_total_score']:.2f}")
        print(f"最高平均分: {stats['max_average_score']:.2f}")
        print(f"最低平均分: {stats['min_average_score']:.2f}")
        print(f"平均平均分: {stats['avg_average_score']:.2f}")

        # 成绩分布统计
        if self.manager.students:
            score_ranges = {
                "优秀 (90-100)": 0,
                "良好 (80-89)": 0,
                "中等 (70-79)": 0,
                "及格 (60-69)": 0,
                "不及格 (<60)": 0
            }

            for student in self.manager.students:
                avg = student.average_score
                if avg >= 90:
                    score_ranges["优秀 (90-100)"] += 1
                elif avg >= 80:
                    score_ranges["良好 (80-89)"] += 1
                elif avg >= 70:
                    score_ranges["中等 (70-79)"] += 1
                elif avg >= 60:
                    score_ranges["及格 (60-69)"] += 1
                else:
                    score_ranges["不及格 (<60)"] += 1

            print("\n平均分分布:")
            for range_name, count in score_ranges.items():
                percentage = (count / stats['total_students']) * 100
                print(f"  {range_name}: {count}人 ({percentage:.1f}%)")

    def display_student_detail(self, student: Student):
        """显示学生详细信息"""
        print("\n" + "=" * 60)
        print("学生详细信息")
        print("=" * 60)
        print(f"学号: {student.student_id}")
        print(f"姓名: {student.name}")
        print(f"性别: {student.gender}")
        print(f"年龄: {student.age}")
        print(f"班级: {student.class_name}")
        print(f"电话: {student.phone}")
        print("-" * 60)
        print("成绩信息:")
        for subject, score in student.scores.items():
            print(f"  {subject}: {score}")
        print(f"总分: {student.total_score}")
        print(f"平均分: {student.average_score:.2f}")
        print("=" * 60)

    def run(self):
        """运行系统主循环"""
        print("欢迎使用学生管理系统！")
        print("系统初始化完成，数据已加载。")

        while self.running:
            self.display_menu()

            try:
                choice = input("请选择操作 (1-9): ").strip()

                if choice == '1':
                    self.add_student_interactive()
                elif choice == '2':
                    self.view_all_students()
                elif choice == '3':
                    self.search_by_id()
                elif choice == '4':
                    self.search_by_name()
                elif choice == '5':
                    self.modify_student()
                elif choice == '6':
                    self.delete_student_interactive()
                elif choice == '7':
                    self.display_ranking()
                elif choice == '8':
                    self.display_statistics()
                elif choice == '9':
                    self.exit_system()
                else:
                    print("无效选择，请重新输入 (1-9)")

            except KeyboardInterrupt:
                print("\n\n检测到中断，正在退出...")
                self.exit_system()
            except Exception as e:
                print(f"发生错误: {e}")

    def exit_system(self):
        """退出系统"""
        print("\n正在保存数据...")
        self.manager.save_data()
        print("数据保存完成！")
        print("感谢使用学生管理系统，再见！")
        self.running = False


def main():
    """程序入口点"""
    try:
        system = StudentManagementSystem()
        system.run()
    except Exception as e:
        print(f"系统启动失败: {e}")


if __name__ == "__main__":
    main()