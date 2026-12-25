// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// Student records in an array of structs. Only the owner can change them; anyone can read them,
/// so real personal data does not belong here.
contract StudentRegistry {
    struct Student {
        uint256 rollNo;
        string name;
        string course;
    }

    address public immutable owner;
    Student[] private students;
    uint256 public fallbackCallCount;

    event StudentAdded(uint256 indexed index, uint256 rollNo, string name);
    event StudentUpdated(uint256 indexed index, uint256 rollNo, string name);
    event FallbackCalled(address indexed sender, uint256 value, bytes data);

    modifier onlyOwner() {
        require(msg.sender == owner, "Only the owner can do this");
        _;
    }

    modifier exists(uint256 index) {
        require(index < students.length, "Student does not exist");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function addStudent(uint256 rollNo, string calldata name, string calldata course) external onlyOwner {
        require(bytes(name).length > 0, "Name is required");
        students.push(Student(rollNo, name, course));
        emit StudentAdded(students.length - 1, rollNo, name);
    }

    function updateStudent(uint256 index, uint256 rollNo, string calldata name, string calldata course)
        external
        onlyOwner
        exists(index)
    {
        require(bytes(name).length > 0, "Name is required");
        students[index] = Student(rollNo, name, course);
        emit StudentUpdated(index, rollNo, name);
    }

    function getStudent(uint256 index)
        external
        view
        exists(index)
        returns (uint256 rollNo, string memory name, string memory course)
    {
        Student storage student = students[index];
        return (student.rollNo, student.name, student.course);
    }

    function getStudentCount() external view returns (uint256) {
        return students.length;
    }

    /// Sends the Ether that arrived through the fallback to the owner.
    function withdraw() external onlyOwner {
        (bool success,) = payable(owner).call{value: address(this).balance}("");
        require(success, "Transfer failed");
    }

    /// Runs for plain Ether transfers and for calls to functions that do not exist.
    fallback() external payable {
        fallbackCallCount++;
        emit FallbackCalled(msg.sender, msg.value, msg.data);
    }
}
