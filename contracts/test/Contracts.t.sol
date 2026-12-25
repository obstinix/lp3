// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Bank} from "../src/Bank.sol";
import {SimpleStorage} from "../src/SimpleStorage.sol";
import {StudentRegistry} from "../src/StudentRegistry.sol";

/// The few Foundry cheat codes used here, declared directly so that no library is needed.
interface Vm {
    function prank(address sender) external;
    function deal(address account, uint256 balance) external;
    function expectRevert(bytes calldata message) external;
    function assume(bool condition) external;
}

/// Tries to withdraw again while the bank is still paying out.
contract Thief {
    Bank private immutable bank;
    bool public blocked;

    constructor(Bank target) {
        bank = target;
    }

    function attack() external payable {
        bank.deposit{value: msg.value}();
        bank.withdraw(msg.value);
    }

    receive() external payable {
        try bank.withdraw(1) {}
        catch {
            blocked = true;
        }
    }
}

contract ContractsTest {
    Vm private constant vm = Vm(address(uint160(uint256(keccak256("hevm cheat code")))));
    address private constant alice = address(0xA11CE);
    address private constant bob = address(0xB0B);

    Bank private bank;
    StudentRegistry private registry;

    receive() external payable {}

    function setUp() public {
        bank = new Bank();
        registry = new StudentRegistry();
        vm.deal(alice, 100 ether);
        vm.deal(bob, 100 ether);
    }

    function testFuzz_storageKeepsTheLastValue(uint256 first, uint256 second) public {
        SimpleStorage store = new SimpleStorage();
        store.setValue(first);
        store.setValue(second);
        assert(store.getValue() == second);
    }

    function testFuzz_bankKeepsAccountsApart(uint96 a, uint96 b, uint96 out) public {
        vm.assume(a > 0 && b > 0 && a <= 100 ether && b <= 100 ether && out > 0 && out <= a);
        vm.prank(alice);
        bank.deposit{value: a}();
        vm.prank(bob);
        bank.deposit{value: b}();
        vm.prank(alice);
        bank.withdraw(out);

        assert(alice.balance == 100 ether - uint256(a) + out);
        vm.prank(alice);
        assert(bank.getBalance() == a - out);
        vm.prank(bob);
        assert(bank.getBalance() == b);
        assert(bank.getContractBalance() == uint256(a) + b - out);
    }

    function test_bankRefusesOverdraftsAndZero() public {
        vm.prank(alice);
        bank.deposit{value: 1 ether}();
        vm.expectRevert(abi.encodeWithSignature("Error(string)", "Insufficient balance"));
        vm.prank(bob);
        bank.withdraw(1);
        vm.expectRevert(abi.encodeWithSignature("Error(string)", "Deposit must be greater than zero"));
        bank.deposit();
        vm.expectRevert(abi.encodeWithSignature("Error(string)", "Withdrawal must be greater than zero"));
        bank.withdraw(0);
    }

    function test_bankSurvivesReentrancy() public {
        vm.prank(alice);
        bank.deposit{value: 10 ether}();
        Thief thief = new Thief(bank);
        thief.attack{value: 1 ether}();
        assert(thief.blocked());
        assert(address(thief).balance == 1 ether);
        assert(bank.getContractBalance() == 10 ether);
    }

    function test_registryStoresAndUpdates() public {
        registry.addStudent(7, "Asha", "Physics");
        registry.updateStudent(0, 8, "Asha R", "Maths");
        (uint256 rollNo, string memory name, string memory course) = registry.getStudent(0);
        assert(rollNo == 8 && registry.getStudentCount() == 1);
        assert(keccak256(bytes(name)) == keccak256("Asha R") && keccak256(bytes(course)) == keccak256("Maths"));
    }

    function test_registryRefusesStrangersAndBadInput() public {
        vm.expectRevert(abi.encodeWithSignature("Error(string)", "Only the owner can do this"));
        vm.prank(bob);
        registry.addStudent(1, "Eve", "None");
        vm.expectRevert(abi.encodeWithSignature("Error(string)", "Only the owner can do this"));
        vm.prank(bob);
        registry.withdraw();
        vm.expectRevert(abi.encodeWithSignature("Error(string)", "Name is required"));
        registry.addStudent(1, "", "None");
        vm.expectRevert(abi.encodeWithSignature("Error(string)", "Student does not exist"));
        registry.getStudent(0);
    }

    function test_registryReturnsEtherSentToTheFallback() public {
        (bool plain,) = address(registry).call{value: 1 ether}("");
        (bool unknown,) = address(registry).call{value: 2 ether}(hex"deadbeef");
        assert(plain && unknown && registry.fallbackCallCount() == 2);
        uint256 before = address(this).balance;
        registry.withdraw();
        assert(address(this).balance == before + 3 ether && address(registry).balance == 0);
    }
}
