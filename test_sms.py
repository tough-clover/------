#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生管理系统测试脚本
测试核心功能是否正常工作
"""

import json
import os

# 导入核心类用于测试
import student_management_system as sms


def test_student_class():
    """测试 Student 类"""
    print("=== 测试 Student 类 ===")

    # 创建学生对象
    scores = {"语文": 85.5, "数学": 92.0, "英语": 78.5}
    student = sms.Student(
        student_id="2023001",
        name="张三",
        gender="男",
        age=18,
        class_name="高三1班",
        phone="13800138000",
        scores=scores
    )

    # 测试属性
    assert student.student_id == "2023001"
    assert student.name == "张三"
    assert student.gender == "男"
    assert student.age == 18
    assert student.class_name == "高三1班"
    assert student.phone == "13800138000"
    assert student.scores == scores

    # 测试总分和平均分
    expected_total = 85.5 + 92.0 + 78.5
    expected_average = expected_total / 3
    assert abs(student.total_score - expected_total) < 0.01
    assert abs(student.average_score - expected_average) < 0.01

    # 测试字典转换
    student_dict = student.to_dict()
    assert student_dict["student_id"] == "2023001"
    assert student_dict["total_score"] == expected_total
    assert student_dict["average_score"] == round(expected_average, 2)

    # 测试从字典创建
    student2 = sms.Student.from_dict(student_dict)
    assert student2.student_id == student.student_id
    assert student2.name == student.name

    print("[OK] Student 类测试通过！")


def test_input_validator():
    """测试输入校验类"""
    print("\n=== 测试 InputValidator 类 ===")

    validator = sms.InputValidator()

    # 测试学号校验
    assert validator.validate_student_id("abc123") is True
    assert validator.validate_student_id("ab") is False  # 太短
    assert validator.validate_student_id("abcdefghijk") is False  # 太长

    # 测试姓名校验
    assert validator.validate_name("张三") is True
    assert validator.validate_name("Alice") is True
    assert validator.validate_name("张") is False  # 太短
    assert validator.validate_name("A" * 21) is False  # 太长

    # 测试性别校验
    assert validator.validate_gender("男") is True
    assert validator.validate_gender("女") is True
    assert validator.validate_gender("其他") is False

    # 测试年龄校验
    assert validator.validate_age("18") is True
    assert validator.validate_age("5") is True
    assert validator.validate_age("60") is True
    assert validator.validate_age("4") is False  # 太小
    assert validator.validate_age("61") is False  # 太大
    assert validator.validate_age("abc") is False  # 非数字

    # 测试电话校验
    assert validator.validate_phone("13800138000") is True
    assert validator.validate_phone("1380013800") is False  # 10位
    assert validator.validate_phone("23800138000") is False  # 不是1开头

    # 测试成绩校验
    assert validator.validate_score("85") is True
    assert validator.validate_score("85.5") is True
    assert validator.validate_score("100") is True
    assert validator.validate_score("0") is True
    assert validator.validate_score("-1") is False  # 低于0
    assert validator.validate_score("101") is False  # 高于100
    assert validator.validate_score("abc") is False  # 非数字

    print("[OK] InputValidator 类测试通过！")


def test_student_manager_basic():
    """测试 StudentManager 基本功能"""
    print("\n=== 测试 StudentManager 基本功能 ===")

    # 清空测试数据文件
    test_file = "test_students_data.json"
    if os.path.exists(test_file):
        os.remove(test_file)

    # 创建测试管理器（使用测试文件）
    original_file = sms.StudentManager.DATA_FILE
    sms.StudentManager.DATA_FILE = test_file

    try:
        manager = sms.StudentManager()

        # 创建测试学生
        student1 = sms.Student(
            student_id="001",
            name="李四",
            gender="男",
            age=17,
            class_name="高二1班",
            phone="13900139000",
            scores={"语文": 90, "数学": 85, "英语": 88}
        )

        student2 = sms.Student(
            student_id="002",
            name="王五",
            gender="女",
            age=16,
            class_name="高二2班",
            phone="13700137000",
            scores={"语文": 78, "数学": 92, "英语": 86}
        )

        # 测试添加学生
        assert manager.add_student(student1) is True
        assert manager.add_student(student2) is True

        # 测试重复学号
        duplicate_student = sms.Student(
            student_id="001",  # 重复学号
            name="赵六",
            gender="男",
            age=18,
            class_name="高三1班",
            phone="13600136000",
            scores={"语文": 80, "数学": 85, "英语": 90}
        )
        assert manager.add_student(duplicate_student) is False

        # 测试获取所有学生
        all_students = manager.get_all_students()
        assert len(all_students) == 2

        # 测试按学号查询
        student = manager.get_student_by_id("001")
        assert student is not None
        assert student.name == "李四"

        # 测试按姓名查询
        # 暂时不测试，因为没有同名学生

        # 测试更新学生
        update_data = {"name": "李四 (改名)", "age": 18}
        assert manager.update_student("001", update_data) is True
        updated_student = manager.get_student_by_id("001")
        assert updated_student.name == "李四 (改名)"
        assert updated_student.age == 18

        # 测试删除学生
        assert manager.delete_student("001") is True
        assert manager.delete_student("003") is False  # 不存在的学号

        # 验证删除后
        all_students = manager.get_all_students()
        assert len(all_students) == 1
        assert all_students[0].student_id == "002"

        print("[OK] StudentManager 基本功能测试通过！")

    finally:
        # 恢复原始文件名
        sms.StudentManager.DATA_FILE = original_file
        # 清理测试文件
        if os.path.exists(test_file):
            os.remove(test_file)


def test_student_manager_ranking():
    """测试成绩排名功能"""
    print("\n=== 测试成绩排名功能 ===")

    # 清空测试数据文件
    test_file = "test_ranking_data.json"
    if os.path.exists(test_file):
        os.remove(test_file)

    # 创建测试管理器
    original_file = sms.StudentManager.DATA_FILE
    sms.StudentManager.DATA_FILE = test_file

    try:
        manager = sms.StudentManager()

        # 添加不同成绩的学生
        students = [
            sms.Student(f"00{i+1}", f"学生{i+1}", "男", 17, "测试班", "1380013800{i}",
                       {"语文": 70+i, "数学": 80+i, "英语": 90+i})
            for i in range(5)
        ]

        for student in students:
            manager.add_student(student)

        # 获取排名
        ranking = manager.calculate_ranking()

        # 验证排名顺序（总分应该是递增的，按总分从高到低）
        assert len(ranking) == 5

        # 检查总分是否递减（排名越靠前总分应该越高）
        for i in range(len(ranking) - 1):
            assert ranking[i]["total_score"] >= ranking[i + 1]["total_score"]

        # 检查排名编号
        for i, item in enumerate(ranking, 1):
            assert item["rank"] == i

        print("[OK] 成绩排名功能测试通过！")

    finally:
        sms.StudentManager.DATA_FILE = original_file
        if os.path.exists(test_file):
            os.remove(test_file)


def test_data_persistence():
    """测试数据持久化功能"""
    print("\n=== 测试数据持久化功能 ===")

    test_file = "test_persistence_data.json"
    if os.path.exists(test_file):
        os.remove(test_file)

    original_file = sms.StudentManager.DATA_FILE
    sms.StudentManager.DATA_FILE = test_file

    try:
        # 第一次创建管理器并添加数据
        manager1 = sms.StudentManager()
        student = sms.Student(
            student_id="1001",
            name="测试学生",
            gender="女",
            age=16,
            class_name="测试班级",
            phone="13800138111",
            scores={"语文": 85, "数学": 90, "英语": 88}
        )
        manager1.add_student(student)

        # 验证文件已创建
        assert os.path.exists(test_file)

        # 重新创建管理器并加载数据
        manager2 = sms.StudentManager()

        # 验证数据被正确加载
        loaded_student = manager2.get_student_by_id("1001")
        assert loaded_student is not None
        assert loaded_student.name == "测试学生"

        print("[OK] 数据持久化功能测试通过！")

    finally:
        sms.StudentManager.DATA_FILE = original_file
        if os.path.exists(test_file):
            os.remove(test_file)


def test_integration():
    """集成测试 - 运行简化的交互流程"""
    print("\n=== 集成测试 ===")

    test_file = "test_integration_data.json"
    if os.path.exists(test_file):
        os.remove(test_file)

    # 备份原始文件名
    original_file = sms.StudentManager.DATA_FILE

    try:
        # 使用测试文件
        sms.StudentManager.DATA_FILE = test_file

        # 测试系统运行
        print("1. 创建学生管理系统...")
        system = sms.StudentManagementSystem()

        print("2. 测试输入验证...")
        validator = system.validator
        test_inputs = [
            ("abc123", validator.validate_student_id, True, "学号"),
            ("123", validator.validate_student_id, True, "学号（最小长度）"),
            ("张三", validator.validate_name, True, "中文姓名"),
            ("Alice", validator.validate_name, True, "英文姓名"),
            ("男", validator.validate_gender, True, "性别"),
            ("18", validator.validate_age, True, "年龄"),
            ("高三1班", validator.validate_class_name, True, "班级"),
        ]

        for value, func, expected, desc in test_inputs:
            result = func(value)
            if result != expected:
                print(f"  [FAIL] {desc} 验证失败: {value} -> {result} (期望: {expected})")
            else:
                print(f"  [OK] {desc} 验证通过: {value}")

        print("\n3. 测试管理器功能...")
        manager = system.manager

        # 清理并重新开始
        manager.students.clear()

        # 测试添加学生
        test_student = sms.Student(
            student_id="9999",
            name="集成测试",
            gender="男",
            age=18,
            class_name="集成班",
            phone="13888888888",
            scores={"语文": 95, "数学": 88, "英语": 92}
        )

        result = manager.add_student(test_student)
        if result:
            print("  [OK] 学生添加成功")
        else:
            print("  [FAIL] 学生添加失败")

        # 测试统计功能
        stats = manager.get_statistics()
        if stats:
            print(f"  [OK] 统计功能正常，学生数: {stats['total_students']}")
        else:
            print("  [FAIL] 统计功能异常")

        # 测试保存
        manager.save_data()
        if os.path.exists(test_file):
            print(f"  [OK] 数据文件保存成功: {test_file}")
            # 检查文件内容
            with open(test_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list) and len(data) > 0:
                    print(f"  [OK] 文件包含 {len(data)} 条记录")
                else:
                    print("  [FAIL] 文件内容异常")
        else:
            print("  [FAIL] 数据文件保存失败")

        print("\n[PASS] 集成测试完成！")

    except Exception as e:
        print(f"集成测试错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 恢复原始文件名
        sms.StudentManager.DATA_FILE = original_file
        # 清理测试文件
        if os.path.exists(test_file):
            os.remove(test_file)


def run_all_tests():
    """运行所有测试"""
    print("开始运行学生管理系统测试...")
    print("=" * 60)

    try:
        test_student_class()
        test_input_validator()
        test_student_manager_basic()
        test_student_manager_ranking()
        test_data_persistence()
        test_integration()

        print("\n" + "=" * 60)
        print("[PASS] 所有测试通过！学生管理系统主要功能正常。")
        print("\n要运行完整系统，请执行:")
        print("python student_management_system.py")

    except AssertionError as e:
        print(f"\n[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
    except Exception as e:
        print(f"\n[FAIL] 测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    run_all_tests()